"""Pin the real callback table, all four dispatch parents and result liveness."""
from tools.experiments.game_menu_frame_opacity_150b6e3c_match import *
from tools.experiments.game_menu_frame_opacity_150b6e3c_match import original
import os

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
    dest=O/'interface-v11.json';assert not dest.exists()
    prep=json.loads((O/'preparation-v3.json').read_bytes());assert prep['passed']and not prep['actual_aligned_direct_JAL_ROM']and prep['aligned_pointer_literals']==['0x2314f4']and not prep['bounded_high_low_materialization_candidates']
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin'];elf=(B/'conker/build/conker.us.elf').read_bytes()
    table=rom[0x2314E0:0x23150C];at=elf_slot_offset(elf,0x8008CA20,44);assert len(table)==44 and table==elf[at:at+44]and struct.unpack('>11I',table)[5]==0x150B6E3C
    registry='conker/asm/data/22FF90.rodata.s';text=(B/registry).read_text();part=text.split('dlabel D_8008CA20\n',1)[1].split('enddlabel D_8008CA20',1)[0];lines=[s for s in part.splitlines()if'.word'in s];assert len(lines)==11 and lines[5].split('.word',1)[1].strip()==FN and part.count(FN)==1
    (O/'original-registry-v11.bin').write_bytes(table)
    parents=[('func_15167B44','conker/asm/nonmatchings/game_1944C0/func_15167B44.s',0x15167B68),('func_15167E0C','conker/asm/nonmatchings/game_1944C0/func_15167E0C.s',0x151680F4),('func_15168BAC','conker/asm/nonmatchings/game_1944C0/func_15168BAC.s',0x15168BCC),('func_15169988','conker/asm/196DB0.s',0x151699AC)]
    full=struct.unpack('>%dI'%(len(rom)//4),rom);pairs=[]
    for i,w in enumerate(full):
        if w>>26!=15 or w&65535!=0x8009:continue
        reg=w>>16&31
        for j in range(i+1,min(i+17,len(full))):
            low=full[j]
            if low>>26==35 and low>>21&31==reg and low&65535==0xCA20:pairs.append((4*i,4*j))
    expected=[(0x195000,0x195010),(0x19558C,0x19559C),(0x196068,0x196078),(0x196E44,0x196E54)];assert pairs==expected,pairs
    rows={};supplemental={};controls=0
    for name,path,call in parents:
        p=B/path
        if not p.exists():
            h=sha(R/path);p.parent.mkdir(parents=True,exist_ok=True);os.link(R/path,p);assert sha(p)==h;supplemental[path]=h
        part,rs,blob=original(p.read_text(),name);start=int(rs[0][1],16);rom_at=int(rs[0][0],16);assert blob==rom[rom_at:rom_at+len(blob)]
        output=O/('original-parent-'+name+'.bin');assert not output.exists();output.write_bytes(blob);(O/('original-parent-'+name+'.s')).write_text(part+'\n')
        body=struct.unpack('>%dI'%len(rs),blob);code=dict(zip(range(start,start+len(blob),4),body));assert code[call]==0x0320F809 and code[call+4]==0
        result={bank:audit(code,call+8,bank,reg)for bank,reg in(('GP',2),('FP',0))}
        for bank,reg,bad in(('GP',2,0x44820000),('FP',0,0x46000086)):
            changed=dict(code);changed[call+8]=bad
            try:audit(changed,call+8,bank,reg)
            except AssertionError:controls+=1
            else:raise AssertionError(('Ineffective return liveness control',name,bank))
        off=elf_slot_offset(elf,start,len(blob));canonical=elf[off:off+len(blob)];rows[name]=dict(VA=hex(start),ROM=hex(rom_at),words=len(rs),frame=65536-(body[0]&65535)if body[0]>>16==0x27BD else 0,SHA256=sha(output),original_ASM=path,JALR=hex(call),return_PC=hex(call+8),post_callback_result_liveness=result,canonical_parent_code_matches_original=canonical==blob,canonical_window_SHA256=hashlib.sha256(canonical).hexdigest())
    assert controls==8
    for owner in('conker/src/game_1944C0.c','conker/src/game/generated_196DB0.c'):
        source=(B/owner).read_text();assert 'D_8008CA20' in source and ('(*D_8008CA20[])(void *)'in source or '(*RecordPhaseCallback)(void *)'in source)
    row=dict(passed=True,minimum_API_supported='void(void *)',actual_registry='D_8008CA20[5]',registry_SHA256=sha(O/'original-registry-v11.bin'),complete_registry_ROM_and_frozen_ELF_equal=True,all_four_complete_indirect_parents=rows,complete_ROM_registry_load_pairs=[[hex(a),hex(b)]for a,b in pairs],result_liveness_mutation_controls=controls,COP1_banks_and_likely_delay_slots_explicit=True,parent_return_not_claimed_as_parent_API_proof=True,supplemental_original_inputs=supplemental,root_has_no_helpers=True,authentic_caller_execution_and_source_qualification_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
