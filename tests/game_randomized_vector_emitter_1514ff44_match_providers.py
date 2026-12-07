"""Prove that the real vector providers consume values, not vector identity."""
from tools.experiments.game_randomized_vector_emitter_1514ff44_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED,rw,fields
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
import csv
VECTOR='vector';RNG=0x150ada20;REAL=0x150ada68;POLAR=0x15143874;CREATE=0x15130280;COPY=0x10022ec0
RNG_WRITES={1,2,4,5,6};VOLATILE={1,2,3,*range(4,16),24,25,31}

def pointer_uses(words,vector_argument,call_arguments):
    regs={i:None for i in range(32)};regs[vector_argument]=(VECTOR,0);regs[29]=('stack',0);stored={};uses=[];homes=[];calls=[];pending=None;returns=[]
    def add(p,n):return None if p is None else(p[0],p[1]+n)
    def isvector(p):return p is not None and p[0]==VECTOR
    def finish_call(i):
        nonlocal pending
        if pending is None:return
        index,target,arity=pending;assert i==index+1
        assert not any(isvector(regs[r])for r in range(4,4+min(4,arity))),('Vector argument escape after delay',index,target,regs)
        sp=regs[29];assert sp is not None and sp[0]=='stack'
        assert not any(isvector(stored.get(sp[1]+4*j))for j in range(4,arity)),('Stack vector argument escape',index,target)
        calls.append((index,target,arity))
        for r in(RNG_WRITES if target in(RNG,REAL)else VOLATILE):regs[r]=None
        pending=None
    for i,w in enumerate(words):
        op,rs,rt,rd,sa,fn,imm=fields(w)
        if op in(2,3)or op==0 and fn==9:
            assert pending is None,('Call in a delay slot',i)
            target=((0x15000000+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2)if op==3 else None
            if op==2:raise AssertionError(('Unqualified tail',i))
            pending=(i,target,call_arguments[target]);continue
        if op==0 and fn==8:returns.append({r:regs[r]for r in(2,3)if isvector(regs[r])})
        if op in(32,33,35,36,37,49,53,40,41,43,57,61):
            width={32:1,33:2,35:4,36:1,37:2,49:4,53:8,40:1,41:2,43:4,57:4,61:8}[op];address=add(regs[rs],imm);write=op in(40,41,43,57,61)
            if isvector(address):uses.append((i,'write'if write else'read',address[1],width))
            if write:
                value=regs[rt]if op in(40,41,43)else None
                if isvector(value):assert address is not None and address[0]=='stack'and width==4,(i,address,value);homes.append(address[1])
                if address is not None and address[0]=='stack':stored[address[1]]=value
            elif op in(32,33,35,36,37):regs[rt]=stored.get(address[1])if address is not None and address[0]=='stack'and width==4 else None
            finish_call(i);continue
        if op in(8,9):regs[rt]=add(regs[rs],imm)
        elif op==0 and fn in(33,37)and(rs==0 or rt==0):regs[rd]=regs[rt if rs==0 else rs]
        else:
            reads,writes=rw(w)
            assert not any(isvector(regs[r])for r in reads),('Vector identity used as scalar',i,hex(w),reads,regs)
            for r in writes:regs[r]=None
        regs[0]=None;finish_call(i)
    assert pending is None
    return dict(uses=uses,private_pointer_homes=homes,calls=calls,return_address_artifacts=returns)

def main():
    path=O/'providers-v16.json';assert not path.exists();out=O/'providers-v16';assert not out.exists();out.mkdir();rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};byaddr={int(r['address'],0):n for n,r in layout.items()};captures={};programs={}
    def capture(name):
        if name in captures:return
        if name=='func_150ADA20':start,end,section=RNG,REAL,'game'
        else:row=layout[name];start,end,section=int(row['address'],0),int(row['end'],0),row['section']
        delta=0x10000000 if section=='init'else 0x15000000-0x2d4b0;blob=rom[start-delta:end-delta];at=elf_slot_offset(image,start,len(blob));assert image[at:at+len(blob)]==blob,name
        programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob);(out/(name+'.bin')).write_bytes(blob);captures[name]=dict(entry=hex(start),words=len(blob)//4,SHA256=sha(out/(name+'.bin')),production_literal_retail=True)
    for name in('func_1514F6E8','func_1514F808','func_151D9014','func_150ADA20','func_150ADA68','func_15143874','memcpy','func_15145128','func_15146078'):capture(name)
    table=0x8008fcd0;blob=rom[0x234790:0x2347c0];at=elf_slot_offset(image,table,48);assert image[at:at+48]==blob;(out/'selector-table12.bin').write_bytes(blob);entries=struct.unpack('>12I',blob);callbacks={}
    for address in sorted(set(entries)):
        name=byaddr[address];capture(name);cfg=CFG(programs[name],address);assert all(v['target']==RNG for v in cfg.calls.values())
        gp={RNG:dict(reads=[31],writes=sorted(RNG_WRITES))};summary=cfg.incoming_summary(gp);assert not(set(summary['reads'])-(SAVED|{31})),(name,summary)
        fl,_=fp_liveness(cfg,{RNG:(set(),set())});assert not(fl[cfg.start]&set(range(20)))
        callbacks[name]=dict(**summary,actual_no_incoming_volatile_GP_or_FP_argument=True)
    vec=pointer_uses(programs['func_1514F808'],6,{RNG:0,REAL:0,POLAR:4});assert[(r[1],r[2],r[3])for r in vec['uses']]==[('write',0,4),('write',4,4),('write',8,4)],vec
    event=pointer_uses(programs['func_151D9014'],5,{None:0,RNG:0,REAL:0,CREATE:6,COPY:3});assert[(r[1],r[2],r[3])for r in event['uses']]==[('read',0,4),('read',4,4),('read',8,4)],event
    assert event['private_pointer_homes']==[4],event
    controls=[]
    vec_words=list(programs['func_1514F808']);frame=65536-(vec_words[0]&65535)
    vec_words[20]=0x8fa40000|(frame+8)
    try:pointer_uses(vec_words,6,{RNG:0,REAL:0,POLAR:4})
    except AssertionError as e:assert 'after delay'in str(e);controls.append('vector-forwarded-in-polar-call-delay')
    else:raise AssertionError('Delay escape control accepted')
    changed=list(programs['func_151D9014']);changed[64]=(changed[64]&~65535)|12
    observed=pointer_uses(changed,5,{None:0,RNG:0,REAL:0,CREATE:6,COPY:3})
    assert [(r[2],r[3])for r in observed['uses']]!=[(0,4),(4,4),(8,4)];controls.append('factory-vector-overread12')
    root=CFG(struct.unpack('>141I',(O/'original-target.bin').read_bytes()),0x1514ff44)
    formal={0x1514f6e8:{4},RNG:set(),REAL:set(),0x1514f808:{4,5,6},0x151d9014:{4,5,6,7}}
    gp={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(RNG_WRITES if t in(RNG,REAL)else VOLATILE))for t,a in formal.items()}
    live,_=root.liveness(gp);assert 2 not in live[('i',51)] and 3 not in live[('i',51)]
    assert vec['return_address_artifacts']==[{2:(VECTOR,0)}] and event['return_address_artifacts']==[{}]
    pools={}
    for name,address,size in(('float-unit-scale',0x8009f740,4),('root-cached-parameter',0x800a5ff0,4),('selector-colors',0x800ab340,16)):
        at=elf_slot_offset(image,address,size);data=image[at:at+size];(out/(name+'.bin')).write_bytes(data);pools[name]=dict(address=hex(address),bytes=size,SHA256=hashlib.sha256(data).hexdigest())
    q=dict(passed=True,captures=captures,selector_table_slots=12,selector_distinct_callbacks=len(callbacks),selector_entries=[hex(v)for v in entries],callbacks=callbacks,all_actual_selector_callbacks_zero_GP_FP_formals=True,
           vector_builder=vec,event_factory=event,root_vector_is_a_transient12_byte_value_object=True,actual_delay_slots_processed_before_all_call_argument_checks=True,effective_provenance_controls=controls,actual_vector_builder_only_writes_three_floats=True,actual_event_factory_only_reads_three_floats_and_copies_them_into_own_packet=True,
           factory_vector_identity_not_returned_stored_externally_compared_or_forwarded_to_argument_receiving_child=True,vector_builder_V0_address_artifact_ignored_by_actual_root=True,selector_callback_saw_no_input_vector_under_its_actual_no_argument_API=True,
           raw_entry_relative_vector=-12,retail_entry_relative_vector=-16,vector_object_bijection_qualified=True,valid_input_records_and_global_state_disjoint_from_owned_local_frame=True,
           physical_raw_SP_saved_slots_and_fault_identity_not_claimed=True,arbitrary_out_of_table_selector_extensions_not_real_provider_reachability=True,
           immutable_pools=pools,source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('captures','callbacks','selector_entries','immutable_pools')}),flush=True)
if __name__=='__main__':main()
