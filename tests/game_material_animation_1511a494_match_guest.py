"""Animation oracle with the original index scan and bounded load/queue effects."""
from tools.tests.game_material_animation_1511a494_match_qualify import *
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from dataclasses import dataclass
import itertools
ACTOR=0x30000
COMMANDS=0x50000
TABLE=0x80089324
CATEGORY=0x800BE9F0
INDEX=0x1511A410
LOADER=0x1510D0EC
QUEUE=0x1510D874
U=lambda x:x&0xffffffff
ROWS=json.loads((O/'providers-v13.json').read_bytes())['actual_table_24_rows']
TABLE_DATA=(O/'original-animation-table-v13.bin').read_bytes()
FRAMES={int(r['pointer'],16):(O/('original-frame-list-%02d-v13.bin'%r['index'])).read_bytes() for r in ROWS}
HELPER=dict(zip(range(INDEX,INDEX+132,4),struct.unpack('>33I',(O/'original-func_1511A410.bin').read_bytes())))
@dataclass(frozen=True)
class Vector:
    row:int=0
    packed:int=0
    step:int=0
    phase:int=0
    mode:int=0
    alias:int=0
    tags:int=2
    wild:int=0

def fixture(c):
    m={STACK+c.phase+i:(i*17+165)&255 for i in range(-768,256)}
    m.update({ACTOR+i:(i*19+90)&255 for i in range(256)})
    m.update({COMMANDS+i:0 for i in range(64)})
    for base,bs in [(TABLE,TABLE_DATA),*FRAMES.items()]:
        m.update({base+i:v for i,v in enumerate(bs)})
    r=ROWS[c.row]
    put(m,CATEGORY,r['category'] if c.row>=0 else 0xFFFFFFFF)
    put(m,ACTOR+0x54,r['material'] | (0 if c.wild else 0x8000),2)
    if c.wild:m[TABLE+c.row*12+6]=255
    put(m,ACTOR+0x1C,COMMANDS)
    put(m,ACTOR+0x80,c.packed)
    put(m,ACTOR+0x84,c.step)
    m[COMMANDS+8]=253 if c.tags else 1
    m[COMMANDS+24]=253 if c.tags==2 else 1
    m[COMMANDS+32]=223
    return m

def streams():
    return (struct.unpack('>154I',(O/'original-target.bin').read_bytes()),
        tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),
        tuple(bound_blob(*payload(O/'selected-v40-generated.o',FN),SYMBOLS)))

def expected(c):
    r=ROWS[c.row]
    if c.row<0:return c.packed,c.step,None
    # An index of zero is valid, but also denotes a missing second command.
    packed=c.packed or (0x30001 if c.tags==2 else c.tags)
    word=packed if c.alias else c.step
    d=((word>>16)^32768)-32768 or 1
    ticks=(word&65535)+d
    period=r['period']
    if ticks<0 and r['bounce']:
        ticks,d=period,1
    elif ticks>=r['count']*period:
        if r['bounce']:ticks,d=(r['count']-1)*period,-1
        else:ticks,d=ticks-r['count']*period,1
    assert 0<=ticks<r['count']*period
    resource=r['resource_ids'][ticks//period]
    result=U((d<<16)|ticks)
    return (result if c.alias else packed), (c.step if c.alias else result), (resource,3 if r['category']in(6,59)else 62,packed>>16)

class Animation(Instructions):
    def __init__(self,w,c):
        self.h=STACK+c.phase
        super().__init__(w,fixture(c),c,entry=ENTRY,arguments=(ACTOR,ACTOR+128,ACTOR+(128 if c.alias else 132)),connected=HELPER)
        self.initial=dict(self.memory)
    def record_call(self,t):
        n={INDEX:2,LOADER:4,QUEUE:5}[t]
        self.calls.append((t,tuple(map(U,self.arguments(n)))))
    def hook(self,t):
        assert t in (LOADER,QUEUE)
        if t==LOADER and self.case.mode!=1:self.put(self.calls[-1][1][1],0x48,4)
        if t==QUEUE and self.case.mode==2:self.put(ACTOR+132,0xbadc0ffe,4)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.r[2]=0x80000000 if self.case.mode==1 else 0xffffffec
        self.hi,self.lo=0xdead1010,0xdead1011

def state(m):
    return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.condition

def run_one(w,c):
    m=Animation(w,c).run()
    a,b,params=expected(c)
    calls=[]
    if params:
        resource,priority,second=params
        if not c.packed:calls.append((INDEX,(COMMANDS,m.h-32)))
        addr=0x80000000 if c.mode==1 else 0xffffffec
        extent=read(m.initial,m.h-8) if c.mode==1 else 0x48
        palette=U(addr+extent-32) if second else 0
        calls.extend([(LOADER,(resource,m.h-8,priority,0)),(QUEUE,(ACTOR,addr,palette,4,5))])
    assert calls==m.calls,(c,calls,m.calls)
    public=lambda data:{p:v for p,v in data.items() if not m.h-768<=p<m.h+256}
    other=public(m.initial)
    put(other,ACTOR+128,a);put(other,ACTOR+132,b)
    assert other==public(m.memory),(c,a,b,read(m.memory,ACTOR+128),read(m.memory,ACTOR+132))
    return m

def vectors():
    yield Vector(-1)
    for r in ROWS:
        n=r['count']*r['period'];i=r['index']
        for j in range(n):
            yield Vector(i,0x30001,0x10000|j,8*(j%2),j%3)
        for step,phase,packed in itertools.product((0,n-1,0xffff0001,0x10000|n),(0,8),(0,1,0x80000002)):
            yield Vector(i,packed,step,phase,phase//8)
        for mode,tags in itertools.product((0,1,2),(0,1,2)):
            yield Vector(i,0,0,0,mode,0,tags)
        if r['bounce']:
            for step in (0xffff0000,0x80000000,0x7fffffff,0xffffffff):
                yield Vector(i,1,step,0,0)
    for packed in (0,1,0x30001):
        yield Vector(0,packed,0,0,0,1)
        yield Vector(0,packed,0,8,0,0,2,1)

def main():
    dest=O/'guest-v42.json'
    assert not dest.exists()
    programs=streams();seen=set();cases=list(vectors())
    for c in cases:
        ms=[run_one(w,c) for w in programs]
        assert state(ms[0])==state(ms[1])==state(ms[2]),c
        seen.update(ms[0].visits)
    cuts=0;spill=0
    for c in [Vector(-1),Vector(),Vector(23,0x10001,8,8,1),Vector(0,0,0xffff0000,8),Vector(0,1,14)]:
        full=Animation(programs[0],c).run()
        for cut in range(full.all_accesses):
            ms=[]
            for w in programs:
                m=Animation(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:ms.append(m)
                else:raise AssertionError('Access cut did not fire')
            assert state(ms[0])==state(ms[1])==state(ms[2])
            if ms[0].current_pc==ENTRY+42*4:
                assert ms[0].delay_of is None and ms[0].r[31]==0xdead0000
                spill+=1
            cuts+=1
    assert spill==2
    result=dict(passed=True,cases=len(cases),executions=len(cases)*3,original_index_helper=True,all_24_rows_and_all_phase_ticks=True,access_cuts=cuts,access_cut_runs=3*cuts,first_spill_fault_pairs=spill,all_register_memory_trace_and_fault_states_equal=True,unvisited_words=[i for i in range(154) if ENTRY+4*i not in seen],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
