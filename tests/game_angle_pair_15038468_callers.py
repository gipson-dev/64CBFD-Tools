"""Complete original 122-word parent and three explicitly bounded caller windows.

Only angle-helper effects are opaque. No recovered original parent C, full
1293-word caller execution, computed-route census or hardware claim is made.
"""
from dataclasses import replace
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_angle_pair_15038468_reference import Case, Oracle, state, fixture, reference, bits, read, STACK, ENTRY, COEFFICIENT, FIRST, SECOND, fp32
from tools.experiments.game_angle_pair_15038468_programs import streams
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PARENT=0x15037698;MATRIX=0x60000;RESULT=0x70000;TABLE=0x800cc4a4

def program(name):
    text=(O/(name+'-original.s')).read_text();rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]+) \*/',text)
    rom=(R/'conker/conker.us.bin').read_bytes()
    for off,pc,w in rows:assert struct.unpack_from('>I',rom,int(off,16))[0]==int(w,16)
    return {int(pc,16):int(w,16)for _,pc,w in rows}

def transform(c,source,destination):
    op=lambda f,a,b:fp32.operation(a,b,f,c.fcsr&3)[0]
    delta=[op(1,v,source[12+i])for i,v in enumerate((c.x,c.y,c.z))]
    return tuple(op(0,op(2,destination[4*i+2],delta[2]),op(0,op(2,delta[0],destination[4*i]),op(2,delta[1],destination[4*i+1])))for i in range(3))

def main():
    target_packet.prepare()
    leafs=streams();parent=program('func_15037698');large=program('func_15038620');count=0;coverage=set();outcomes=set();parent_calls=0
    for index,(mode,rm,phase,gate,limit)in enumerate(itertools.product((0,1,2,3,4,0xffffffff),range(4),(0,8),range(3),(0.,17.,180.))):
        c=Case(mode=mode,phase=phase,fcsr=rm,returns=(bits((17.,181.,-181.)[index%3]),bits(17.)),effects=index%4,coefficient=bits(1.),seed=index%7)
        h=STACK+phase;memory=fixture(c)
        memory.update({RESULT+i:0xa5 for i in range(16)})
        source=[bits(float(i%3-1))for i in range(16)];dest=[bits(1. if i in(0,5,10,15)else 0.)for i in range(16)]
        source[12:15]=[bits(1.),bits(-2.),bits(3.)]
        same=index%2==0
        for j,values in enumerate((source,dest)):
            for i,v in enumerate(values):put(memory,MATRIX+64*j+4*i,v)
        selected=source if same else dest
        put(memory,TABLE+812*(index%3),0 if gate==1 else MATRIX)
        for p,v in [(h-104+0x38,bits(181.)),(h-104+0x34,bits(17.))]:put(memory,p,v)
        arguments=(index%3,0,0 if same else 1,c.x,c.y,c.z,RESULT,bits(limit),int(gate==2),mode)
        ms=[]
        for leaf in leafs:
            connected=dict(zip(range(ENTRY,ENTRY+440,4),leaf));m=Oracle(list(parent.values()),c,memory,arguments,entry=PARENT,connected=connected).run();ms.append(m)
        assert state(ms[0])==state(ms[1]),('complete parent raw',index)
        assert state(ms[0],True)==state(ms[2],True),('complete parent normalized',index)
        m=ms[0];coverage|=m.visits&set(parent)
        if gate==2:expected=1
        elif gate==1:expected=0
        else:
            actual=next(args for target,args in m.calls if target==ENTRY);vector=transform(c,source,selected)
            assert actual==(h-104+0x38,h-104+0x34,*vector,mode),('six-word interface',index,actual,vector)
            parent_calls+=1
            lc=replace(c,x=vector[0],y=vector[1],z=vector[2],first=bits(181.),second=bits(17.),alias=0)
            result=reference(fixture(lc),lc)
            first=read(result['memory'],FIRST);second=read(result['memory'],SECOND)
            assert read(m.memory,actual[0])==first and read(m.memory,actual[1])==second
            expected=int(fp32.operation(first,bits(limit),60,m.fcsr&3)[0]and fp32.operation(bits(-limit),first,60,m.fcsr&3)[0])
        assert m.r[2]==expected,('parent result',index,m.r[2],expected)
        assert [read(m.memory,RESULT+4*i)for i in range(3)]==([c.x,c.y,c.z]if expected else[0xa5a5a5a5]*3)
        if gate:assert not m.calls
        outcomes.add((gate,expected));count+=1
    # These windows include original matrix-vector argument preparation, JAL
    # and its delay-slot fifth argument, plus the named bounded continuation.
    windows=[(0x15038ad4,0x15038bb8,0x15038b70,8),(0x15038d70,0x15038e3c,0x15038e14,8),(0x15038f5c,0x15039018,0x15038ff4,2)]
    window_count=0;receipts=[]
    for start,end,call,base_register in windows:
        code={p:w for p,w in large.items()if start<=p<end};seen=set()
        assert code[call]==0x0d40e11a and code[call+4]==0xe7ac0010
        for index,(mode,rm,phase)in enumerate(itertools.product((0,1,2,3,4,0xffffffff),range(4),(0,8))):
            c=Case(mode=mode,fcsr=rm,phase=phase,effects=index%4);h=STACK+phase;memory=fixture(c)
            memory.update({h+i:0 for i in range(512,1024)})
            for i in range(16):put(memory,MATRIX+4*i,bits(1. if i in(0,5,10,15)else 0.))
            put(memory,h+0x40,bits(5.));put(memory,h+0x208,bits(3.));put(memory,h+0x20c,bits(4.));put(memory,h+0x210,bits(5.))
            put(memory,h+0x1f8,bits(181.));put(memory,h+0x1f4,bits(17.));put(memory,0x80098650,bits(1.));put(memory,h+0x298,mode)
            ms=[]
            for leaf in leafs:
                m=Oracle(list(code.values()),c,memory,(h+0x1f8,h+0x1f4,0,0),entry=start,connected=dict(zip(range(ENTRY,ENTRY+440,4),leaf)))
                m.r[base_register]=MATRIX;m.r[9]=mode;m.f[8]=bits(3.);m.f[4]=bits(4.);m.f[6]=bits(3.);m.f[10]=bits(5.)
                m.code=WindowCode(m.code,m);m.code.ends=(end,)
                try:m.run();raise AssertionError('Caller window did not reach boundary')
                except WindowBoundary:pass
                ms.append(m)
            assert state(ms[0])==state(ms[1]),('bounded raw',hex(start),index)
            assert state(ms[0],True)==state(ms[2],True),('bounded normalized',hex(start),index)
            actual=ms[0].calls[0];assert actual[0]==ENTRY and actual[1][:2]==(h+0x1f8,h+0x1f4)and actual[1][5]==mode
            seen|=ms[0].visits&set(code);window_count+=1
        assert seen==set(code)
        receipts.append(dict(start=hex(start),end_exclusive=hex(end),original_call=hex(call),words=len(code),cases=48,all_window_words_covered=True))
    # The complete parent's matrix path and both bypass gates cover all words.
    missing=sorted(set(parent)-coverage)
    assert not missing
    q=dict(full_original_parent_words=122,parent_cases=count,parent_leaf_calls=parent_calls,parent_executions=count*3,parent_words_executed=len(coverage),unexecuted_parent_words=[hex(p)for p in missing],gate_outcomes=sorted(outcomes),bounded_other_caller_windows=receipts,window_cases=window_count,window_executions=window_count*3,all_four_original_JAL_routes_exercised=True,six_o32_argument_words_checked=True,complete_memory_GPRs_V0_F0_F1_preserved_FPRs_FCSR_calls_accesses_and_FP_events_correspond=True,normalized_complete_register_state_equal=True,large_parent_complete_execution_claimed=False,original_parent_C_execution_claimed=False,original_angle_helper_execution_claimed=False,hardware_acceptance_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
