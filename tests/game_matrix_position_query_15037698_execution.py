"""Connected original helper, public/home/frame aliases and concrete IEEE cases."""
from pathlib import Path
from functools import lru_cache
import itertools,json,struct,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.tests.game_matrix_position_query_15037698_models import old,fp,bits,put,read,ENTRY,LEAF,TABLE,MATRIX,RESULT
from tools.tests.game_matrix_position_query_15037698_programs import streams
U=lambda n:n&0xffffffff
@lru_cache(maxsize=1)
def helper():
    data=(R/'conker/conker.us.bin').read_bytes();return dict(zip(range(LEAF,LEAF+440,4),struct.unpack_from('>110I',data,0x65918)))
def fixture(c,actor=0,source=0,basis=1,gate=0,alias=0,bank=MATRIX,exceptional=0,limit=18.):
    h=old.STACK+c.phase;memory=old.fixture(c);memory.update({RESULT+i:0xa5 for i in range(64)});memory.update({MATRIX+i:0xa5 for i in range(-64,192)})
    for offset,index in enumerate(dict.fromkeys((source,basis))):
        at=U(bank+(U(index)<<6));values=[bits(float((j%5)-2))if index==source else bits(1. if j in(0,5,10,15)else 0.)for j in range(16)]
        values[12:15]=list(map(bits,(1.,-2.,3.)))
        if exceptional:
            values[0]=[0x80000000,1,0x7f7fffff,0x7f800000,0x7fc12345,0x7fa12345][(exceptional-1)%6]
            values[2]=0x7fc54321 if exceptional>=5 else bits(1.)
        for j,value in enumerate(values):put(memory,U(at+4*j),value)
    put(memory,U(TABLE+812*U(actor)),0 if gate==1 else bank)
    put(memory,h-104+0x38,c.first);put(memory,h-104+0x34,c.second)
    out=[RESULT,MATRIX,MATRIX+68,h,h+4,h+8,h+12,h+16,h+20,h+24,h+28,h+32,h+36,h-104+0x38,h-104+0x48][alias]
    return memory,(U(actor),U(source),U(basis),c.x,c.y,c.z,out,bits(limit),int(gate==2),U(c.mode))
def machine(words,c,memory,args):return old.Oracle(words,c,memory,args,entry=ENTRY,connected=helper())
def common(m):return(m.memory,m.r[2],tuple(m.r[i]for i in(*range(16,24),26,27,28,29,30,31)),m.f[20:],m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations)
def complete(m):return(old.state(m,True),m.current_pc,m.delay_of,m.all_accesses,m.visits)
def main():
    programs=streams();coverage=[set(),set(),set()];runs=0;alias_cases=wide_cases=private_cases=0;cases=[]
    for i,(mode,rm,gate,same,effects)in enumerate(itertools.product((0,1,2,3,4,0xffffffff),range(4),range(3),(0,1),(0,1,3,12))):
        c=old.Case(mode=mode,fcsr=rm,phase=8*(i&1),seed=i%7,effects=effects,coefficient=bits(1.),returns=(bits((-17.,0.,17.,181.)[i%4]),bits(1.)))
        cases.append((c,dict(actor=i%3,basis=0 if same else 1,gate=gate,alias=i%15),'ordinary'))
    for i,(actor,source,basis)in enumerate(itertools.product((0,0xffffffff,0x7fffffff,0x80000000),(0,0xffffffff,0x04000000),(0,1,0x80000000))):
        c=old.Case(mode=i%4,phase=8*(i&1),fcsr=i%4,coefficient=bits(1.),returns=(bits(0.),bits(1.)));cases.append((c,dict(actor=actor,source=source,basis=basis),'wide'))
    for i,(mode,bank_offset,alias)in enumerate(itertools.product((0,3,4),(-32,4),(0,3,8,13,14))):
        c=old.Case(mode=mode,phase=8*(i&1),fcsr=i%4,coefficient=bits(1.),returns=(bits(0.),bits(1.)));cases.append((c,dict(bank=old.STACK+c.phase+bank_offset,alias=alias),'private'))
    for rm,angle,limit in itertools.product(range(4),(-18.,0.,18.,181.),(0.,18.)):
        c=old.Case(fcsr=rm,coefficient=bits(1.),returns=(bits(angle),bits(1.)));cases.append((c,dict(limit=limit),'boundary'))
    for c,options,kind in cases:
        memory,args=fixture(c,**options);ms=[machine(w,c,memory,args).run()for w in programs]
        assert common(ms[0])==common(ms[1]),(kind,options,'raw connected state')
        assert complete(ms[0])==complete(ms[2]),(kind,options,'normalized literal state')
        for n,m in enumerate(ms):coverage[n]|=m.visits&set(range(ENTRY,ENTRY+488,4))
        alias_cases+=int(options.get('alias',0)!=0);wide_cases+=kind=='wide';private_cases+=kind=='private';runs+=1
    exceptional=0;raw_payload_differences=0
    for mode,rm,pattern in itertools.product((0,3,4),range(4),range(1,7)):
        c=old.Case(mode=mode,fcsr=rm,coefficient=bits(1.),returns=(bits(0.),bits(1.)),x=[0x80000000,1,0x7f7fffff,0x7f800000,0x7fc23456,0x7fa23456][pattern-1])
        memory,args=fixture(c,exceptional=pattern);ms=[machine(w,c,memory,args).run()for w in programs]
        assert complete(ms[0])==complete(ms[2]),(mode,rm,pattern,'exceptional literal state')
        assert ms[0].r[2]==ms[1].r[2]and ms[0].fcsr==ms[1].fcsr
        raw_payload_differences+=int(common(ms[0])!=common(ms[1]));exceptional+=1
    assert all(seen==set(range(ENTRY,ENTRY+488,4))for seen in coverage),[[hex(at)for at in sorted(set(range(ENTRY,ENTRY+488,4))-seen)]for seen in coverage]
    row=dict(cases=runs,executions=runs*3,all122_words_in_each_stream_executed=True,connected_original_helper_words=110,explicit_output_home_and_frame_alias_cases=alias_cases,wide_word_index_cases=wide_cases,matrix_bank_in_caller_frame_or_homes_cases=private_cases,original_raw_complete_memory_calls_result_preserved_registers_and_modeled_FP_status_equal=True,normalized_literal_complete_state_equal=True,exceptional_cases=exceptional,exceptional_executions=exceptional*3,raw_exceptional_payload_observation_differences=raw_payload_differences,normalized_IEEE_payload_and_instruction_order_equal_original=True,hardware_NaN_denormal_trap_timing_claimed=False,source_installed=False,matching_credit=0)
    (O/'execution-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
