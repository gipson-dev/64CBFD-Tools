"""Prove bounded scheduling moves and two NOP stutters around identical code."""
from collections import defaultdict
import csv,io,json,struct,subprocess
from tools.experiments import game_radial_oscillation_emitter_15159c08_compile as r
from tools.experiments import game_radial_oscillation_emitter_15159c08_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
SP=0x40000-400;STATE=0x30028
LITERALS=bytes.fromhex('40C90FDB3A83126F3C23D70A45CE2000451620003DCCCCCD3E19999A3E19999A')

def symbols():return{n:s[1]for _,n,s,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
def expand(words):
    mapping={};out=[]
    for i,w in enumerate(words):
        mapping[i]=len(out);out.append(w)
        if i in(59,143):out.append(0)
    mapping[len(words)]=len(out)
    for i,w in enumerate(words):
        op,rs=w>>26,w>>21&31
        if op in(4,5,6,7,20,21,22,23)or op==17 and rs==8:
            target=i+1+(((w&65535)^32768)-32768);assert target in mapping
            delta=mapping[target]-(mapping[i]+1);assert -32768<=delta<32768
            out[mapping[i]]=(w&0xFFFF0000)|(delta&65535)
    return out,mapping

def initial_block(words):
    regs={i:('gpr',i)for i in range(32)};regs.update({0:0,29:SP,16:STATE,14:47,15:0xC01,24:0x200005,25:255,8:0x1205,9:5,10:5,11:12,12:0xFFFFFFFF,13:SP+0x14C})
    fp={i:('fpr',i)for i in range(32)};memory={};events=defaultdict(list)
    for i in range(3):memory[STATE+4*i,4]=('position-word',i)
    for i in range(8):memory[0x800A63C4+4*i,4]=int.from_bytes(LITERALS[4*i:4*i+4],'big')
    for index,w in enumerate(words[59:102],59):
        if not w:continue
        op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31;imm=((w&65535)^32768)-32768
        if op==9:regs[rt]=(regs[rs]+imm)&0xFFFFFFFF
        elif op==15:regs[rt]=(w&65535)<<16
        elif op==17:
            assert rs==4 and rd==28 and rt==0,(index,hex(w));fp[rd]=0
        elif op in(35,49):
            p=(regs[rs]+imm)&0xFFFFFFFF;assert(p,4)in memory,(index,hex(p));v=memory[p,4];events[p,4].append(('R',v))
            if op==35:regs[rt]=v
            else:fp[rt]=v
        else:
            assert op in(40,41,43,57),(index,hex(w));n={40:1,41:2,43:4,57:4}[op];p=(regs[rs]+imm)&0xFFFFFFFF;assert SP<=p<SP+400
            v=fp[rt]if op==57 else regs[rt]
            if isinstance(v,int):v&=(1<<(8*n))-1
            memory[p,n]=v;events[p,n].append(('W',v))
    return regs,fp,memory,dict(events)

def prove(words,truth):
    assert len(words)==323 and len(truth)==325
    expanded,mapping=expand(words);assert len(expanded)==325
    differing=[i for i,(a,b)in enumerate(zip(expanded,truth))if a!=b]
    assert set(differing)<=set(range(59,102))|{143,144},differing
    assert initial_block(expanded)==initial_block(truth)
    assert expanded[143:146]==[truth[144],truth[143],0]
    assert truth[143:146]==[0xE7B00118,0x0D42B69A,0]
    # Both execute the rate store before entering the same RNG helper. Raw
    # returns via its inserted NOP; RA is an internal dead link until next JAL.
    assert all(w>>26!=3 for w in truth[146:158])and truth[158]>>26==3
    for w in truth[146:158]:
        assert w>>21&31!=31 and not(w>>26==0 and w>>16&31==31)
    assert words[:25]==truth[:25]and expanded[102:143]==truth[102:143]and expanded[146:]==truth[146:]
    assert all(not SP+0x178<=p<SP+0x17C and not SP+0x180<=p<SP+0x18C for p,n in initial_block(expanded)[3])
    return dict(identical_words_after_stutters_and_control_retarget=325-len(differing),schedule_indices=differing,
        initialization_per_address_memory_events_and_final_registers_equal=True,
        identical_loop_body_except_rate_store_call_commutation=True,rate_store_before_RNG_entry_in_both=True,
        raw_internal_RA_difference_dead_until_next_JAL=True,all_initial_exit_and_loop_edges_preserved=True,
        all_unwritten_escaping_request_slots_preserved=True)

def main():
    target_packet.prepare()
    p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(r.O/'replay-original-target.o'),str(r.O/'original-func_15159C08.s')],cwd=r.R,capture_output=True,text=True);assert p.returncode==0,p.stderr
    raw,refs=r.payload(r.O/'selected-owner.o',r.FN);original,original_refs=r.payload(r.O/'replay-original-target.o',r.FN)
    assert sections(r.O/'selected-owner.o')['.rodata'][1]==LITERALS
    rom=(r.R/'conker/conker.us.bin').read_bytes();assert rom[0x24AE84:0x24AEA4]==LITERALS
    s=symbols();a=r.bound_blob(raw,refs,{**s,'.rodata':0x800A63C4});b=r.bound_blob(original,original_refs,s)
    assert struct.pack('>325I',*b)==(r.O/'original-func_15159C08.bin').read_bytes()
    proof=prove(a,b);controls=[]
    for name,i,value in(('changed-distance-gate',23,a[23]^1),('changed-private-field',75,a[75]^4),('changed-loop-work',160,a[160]^4),('wrong-loop-edge',303,a[303]^1)):
        bad=list(a);bad[i]=value
        try:prove(bad,b)
        except(AssertionError,KeyError,TypeError):controls.append(name)
        else:raise AssertionError(('Ineffective proof control',name))
    _,mapping=expand(a);rw=struct.unpack('>323I',raw);ow=struct.unpack('>325I',original)
    prior=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');rows=[]
    reloc=lambda v:'|'.join(k+':'+n for k,n in v)or'-'
    for i,w in enumerate(rw):
        j=mapping[i];ar=refs.get(i*4,[]);br=original_refs.get(j*4,[]);insert=i in(59,143)
        if w==ow[j]and ar==br and not insert:continue
        row=dict(filename='generated_185560',function=r.FN,offset=hex(i*4),expected=hex(w),replacement=hex(ow[j]),expected_relocations=reloc(ar),replacement_relocations=reloc(br),note='Bind verified float literals and preserve proved emitter scheduling and two retail NOP slots',insert_after='0x0'if insert else'',insert_after_relocations='-'if insert else'',omit='false');writer.writerow(row);rows.append(row)
    (r.O/'replay-proposed-guards.csv').write_bytes(prior+stream.getvalue().encode())
    proof.update(function=r.FN,raw_words=323,retail_words=325,frame=400,guard_rows=len(rows),insertions=2,inserted_words_are_NOPS=True,omissions=0,
        literal_bytes=32,literal_relocation_sites=sum(n=='.rodata'for rows in refs.values()for k,n in rows),literal_pool_equal_retail=True,
        raw_scope='ordinary disjoint record, readonly literals and private stack; RNG does not expose its internal return link; no raw fault-prefix or timing claim',
        effective_controls=controls,normalization_proved=True,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof),flush=True);return proof
    return proof
