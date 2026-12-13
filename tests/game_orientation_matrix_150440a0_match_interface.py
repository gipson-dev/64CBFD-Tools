"""Pin the real sqrt leaf and inspect GP/FP result liveness in all three callers."""
from tools.experiments.game_orientation_matrix_150440a0_match import *

def registers(w):
    op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63
    gr=set();gw=set();fr=set();fw=set()
    if op==0:
        if fn in(0,2,3,56,58,59):gr={rt};gw={rd}
        elif fn in(4,6,7,20,22,23):gr={rs,rt};gw={rd}
        elif fn==8:gr={rs}
        elif fn==9:gr={rs};gw={rd}
        elif fn in(16,18):gw={rd}
        elif fn in(17,19):gr={rs}
        elif fn in(24,25,26,27,28,29,30,31):gr={rs,rt}
        elif fn in(32,33,34,35,36,37,38,39,42,43,44,45,46,47):gr={rs,rt};gw={rd}
        else:raise AssertionError(('Unclassified SPECIAL',hex(w)))
    elif op in(1,6,7,22,23):gr={rs}
    elif op==2:pass
    elif op==3:gw={31}
    elif op in(4,5,20,21):gr={rs,rt}
    elif op in(8,9,10,11,12,13,14):gr={rs};gw={rt}
    elif op==15:gw={rt}
    elif op in(32,33,35,36,37,39,55):gr={rs};gw={rt}
    elif op in(34,38):gr={rs,rt};gw={rt}
    elif op in(40,41,42,43,44,45,46,63):gr={rs,rt}
    elif op in(49,53):gr={rs};fw={rt}|({rt+1}if op==53 else set())
    elif op in(57,61):gr={rs};fr={rt}|({rt+1}if op==61 else set())
    elif op==17:
        if rs==0:gw={rt};fr={rd}
        elif rs==2:gw={rt}
        elif rs==4:gr={rt};fw={rd}
        elif rs==6:gr={rt}
        elif rs==8:pass
        elif rs in(16,17,20,21):
            fd=w>>6&31;pair=lambda r:{r,r+1}if rs in(17,21)else{r}
            fr=pair(rd)
            if fn in(0,1,2,3)or fn>=48:fr|=pair(rt)
            if fn<48:fw={fd}|({fd+1}if fn in(33,37)or(rs==17 and fn not in(32,36))else set())
        else:raise AssertionError(('Unclassified COP1',hex(w)))
    else:raise AssertionError(('Unclassified opcode',hex(w)))
    return gr-{0},gw-{0},fr,fw

def audit(code,start,bank,register):
    pending=[start];seen=set();stops=[]
    def visit(pc):
        assert pc in code,hex(pc);w=code[pc];sets=registers(w);reads,writes=(sets[0],sets[1])if bank=='GP'else(sets[2],sets[3]);assert register not in reads,('Root result read',bank,register,hex(pc),hex(w));return w,register in writes
    while pending:
        pc=pending.pop()
        if pc in seen:continue
        seen.add(pc);w,killed=visit(pc)
        if killed:stops.append((hex(pc),'new register definition'));continue
        op=w>>26;rs=w>>21&31;rt=w>>16&31
        if op==3:
            visit(pc+4);stops.append((hex(pc),'next ordinary JAL after qualified delay'));continue
        if op==0 and w&63==8:
            assert rs==31,'Indirect jump needs more investigation';visit(pc+4);stops.append((hex(pc),'ordinary parent return, parent API not inferred'));continue
        branch=op in(1,4,5,6,7,20,21,22,23)or(op==17 and rs==8)
        if branch or op==2:
            delay,delay_kill=visit(pc+4);assert delay>>26 not in(1,2,3,4,5,6,7,20,21,22,23)and not(delay>>26==17 and delay>>21&31==8)
            target=(((pc+4)&0xF0000000)|((w&0x3FFFFFF)<<2))if op==2 else pc+4+4*(((w&65535)^32768)-32768)
            likely=op in(20,21,22,23)or(op==1 and rt in(2,3))or(op==17 and rt in(2,3))
            if delay_kill:stops.append((hex(pc+4),'new definition in executed delay'))
            else:pending.append(target)
            if op!=2 and(likely or not delay_kill):pending.append(pc+8)
        else:pending.append(pc+4)
    assert stops;return dict(visited_instructions=len(seen),stops=stops,no_result_read=True)

def main():
    dest=O/'interface-v5.json';assert not dest.exists();prep=json.loads((O/'preparation-v3.json').read_bytes());assert prep['passed'];rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];elf=(B/'conker/build/conker.us.elf').read_bytes()
    helper=rom[0x26530:0x26540];at=elf_slot_offset(elf,0x10026530,16);assert helper==elf[at:at+16]and SYMBOLS['sqrtf']==0x10026530
    hp=O/'original-helper-sqrtf.bin';hp.write_bytes(helper);words=struct.unpack('>4I',helper);assert not any(2 in registers(w)[1]for w in words)
    root=struct.unpack('>135I',(O/'original-target.bin').read_bytes());assert not any(2 in registers(w)[1]for w in root)
    # These controls prevent mistaking a floating register number for a GPR,
    # or overlooking a GPR read by MTC1 / a floating read by MFC1.
    assert registers(0xC7A20010)[1]==set()and registers(0xC7A20010)[3]=={2}
    assert registers(0x44820000)[0]=={2}and registers(0x44020000)[1]=={2}
    audits={};controls=0
    for name,pin in prep['complete_parent_images'].items():
        p=O/('original-parent-'+name+'.bin');assert sha(p)==pin['SHA256'];body=struct.unpack('>%dI'%pin['words'],p.read_bytes());entry=int(pin['ROM'],0)-0x2D4B0+0x15000000;code=dict(zip(range(entry,entry+4*len(body),4),body));audits[name]={}
        for site in pin['sites']:
            pc=int(site,0)-0x2D4B0+0x15000000;assert code[pc]==0x0D411028;start=pc+8
            audits[name][site]={bank:audit(code,start,bank,reg)for bank,reg in(('GP',2),('FP',0))}
            for bank,reg,bad in(('GP',2,0x44820000),('FP',0,0x46000086)):
                changed=dict(code);changed[start]=bad
                try:audit(changed,start,bank,reg)
                except AssertionError:controls+=1
                else:raise AssertionError(('Ineffective result-liveness control',name,bank))
    pin=dict(VA='0x10026530',ROM='0x26530',slot_words=4,SHA256=sha(hp),words=[f'0x{w:08X}'for w in words],complete_ROM_and_frozen_production_ELF_equal=True,frame=0)
    row=dict(passed=True,complete_sqrt_helper=pin,actual_three_callers=audits,result_liveness_mutation_controls=controls,COP1_GPR_FPR_banks_and_likely_delay_slots_explicit=True,original_root_and_real_sqrt_preserve_incidental_GPR2=True,selected_raw_GPR2_transparency_still_requires_verification=True,ordinary_parent_return_not_claimed_as_parent_API_proof=True,minimum_API_supported='void(f32 matrix[4][4],nine f32 coordinates)',authentic_caller_execution_and_C_qualification_still_required=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
