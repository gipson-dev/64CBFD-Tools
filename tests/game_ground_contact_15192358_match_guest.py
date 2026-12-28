"""Ground-contact reference, original/raw/normalized streams and provider ABI."""
import os
if os.environ.get('CBFD_GROUND_CONTACT_LIVE') == '1':
    # Live consumer checks only need the linked symbols, not the frozen IDO recipe.
    import ast, json, struct, subprocess
    from pathlib import Path
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    TOOLROOT = Path(__file__).resolve().parents[1]
    R = Path(os.environ.get('CBFD_CONSUMER_ROOT', str(TOOLROOT.parent))).resolve()
    O = Path(os.environ['CBFD_GROUND_CONTACT_15192358_OUT'])
    SYMBOLS = {n: row[1] for _, n, row, _ in symbol_rows((R/'conker/build/conker.us.elf').read_bytes()) if n}
else:
    from tools.experiments.game_ground_contact_15192358_match import *
from dataclasses import dataclass,replace,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
ENTRY=0x15192358;BURST=0x151d9b8c;RANDF=0x150ada68;RNG=0x150ada20;DIRECTION=0x151436b4;TRAIL=0x151da6f8
EFFECT=0x81100020;POSITION_TOKEN=0xfeed007c;VELOCITY_TOKEN=0xfeed0070
CONSTANTS=(0x3daa25d9,0x3a83126f,0x40c90fdb,0xc496e000,0x455e5000,0x45a6c000,0x3e52f1ab,0x3ccc63f1)
CONSTANT_NAMES=('D_800A80FC','D_800A8100','D_800A8104','D_800A8108','D_800A810C','D_800A8110','D_800A8114','D_800A8118')
FLOATS=(0,0x80000000,1,0x80000001,0x3e800000,0x3f000000,0x3f7fffff,0x3f800000,0xbf800000,0x3f123456,0x7fc12345)
INTEGERS=(0,1,6,7,20,21,0x7fffffff,0x80000000,0xfffffffe,0xffffffff,0x12345678)
U=lambda x:x&0xffffffff
def add(a,b):return bits(floating(a)+floating(b))
def mul(a,b):return bits(floating(a)*floating(b))
@dataclass(frozen=True)
class Case:
    seed:int=0;y:int=0xbf800000;height:int=0;mutation:int=0;phase:int=0;alias:int=0
def effect_address(c):return STACK+c.phase+64 if c.alias else EFFECT
def addresses(c):
    e=effect_address(c);return tuple(sorted({e+i for i in range(-16,0xe0)}|{SYMBOLS[n]+j for n in CONSTANT_NAMES for j in range(4)}))
def public(m,c):return bytes(m[p] for p in addresses(c))
def fixture(c):
    m={STACK+c.phase+j:(j*17+c.seed*13+165)&255 for j in range(-2048,1024)};e=effect_address(c)
    m.update({p:(p*29+c.seed*11+90)&255 for p in addresses(c)})
    for n,v in zip(CONSTANT_NAMES,CONSTANTS):put(m,SYMBOLS[n],v)
    for p,v in((e+0x40,0xc0200000),(e+0x44,c.y),(e+0x48,0x40600000),(e+0xa8,FLOATS[(c.seed+4)%len(FLOATS)]),(e+0xb8,c.height)):put(m,p,v)
    for off,k in((1,1),(0xc,3),(0x2b,5),(0xce,7)):m[e+off]=(c.seed*37+k*53)&255
    return m
def provider_effect(m,c,t,n):
    e=effect_address(c)
    if c.mutation&1:
        for off,k in((1,1),(0xc,3),(0x2b,5),(0xce,7)):m[e+off]=(c.seed*17+k*41+n*13)&255
        for off,k in((0x40,0),(0x44,1),(0x48,2),(0xa8,3),(0xb8,4)):put(m,e+off,FLOATS[(c.seed+n+k)%len(FLOATS)])
    if c.mutation&2:
        for k,name in enumerate(CONSTANT_NAMES):
            if k not in(3,4,5):put(m,SYMBOLS[name],FLOATS[(c.seed+n+k)%len(FLOATS)])
    if c.mutation&4:put(m,STACK+c.phase+4,0x12340000+n)
def result(c,t,n):
    if t==RANDF:return FLOATS[(c.seed+n-1)%len(FLOATS)]
    if t==RNG:return INTEGERS[(c.seed+n-1)%len(INTEGERS)]
    return 0xdeadbeef
def direction(c):return tuple(FLOATS[(c.seed+i+4)%len(FLOATS)] for i in range(3))
def reference(initial,c):
    m=dict(initial);e=effect_address(c);calls=[];obs=[];counts={}
    def call(t,args,position=(),velocity=()):
        counts[t]=counts.get(t,0)+1;n=counts[t];calls.append((t,tuple(map(U,args))))
        obs.append((public(m,c),tuple(position),tuple(velocity)));value=result(c,t,n);provider_effect(m,c,t,len(calls));return value
    if not floating(read(m,e+0x44))<floating(read(m,e+0xb8)):return m,calls,obs,1
    position=(read(m,e+0x40),add(read(m,e+0xb8),0x40000000),read(m,e+0x48))
    scale=mul(read(m,e+0xa8),read(m,SYMBOLS['D_800A80FC']))
    call(BURST,(m[e+0xce],scale,m[e+0x2b],e+0xbc,POSITION_TOKEN,100,0,1,0,m[e+0xc],m[e+1]),position)
    first=call(RANDF,());second=call(RANDF,());third=call(RANDF,())
    a=mul(first,read(m,SYMBOLS['D_800A8104']))
    b=mul(add(mul(second,0x447a0000),read(m,SYMBOLS['D_800A8108'])),read(m,SYMBOLS['D_800A8100']))
    d=mul(add(mul(third,read(m,SYMBOLS['D_800A810C'])),read(m,SYMBOLS['D_800A8110'])),read(m,SYMBOLS['D_800A8100']))
    call(DIRECTION,(a,b,d,VELOCITY_TOKEN));velocity=direction(c)
    scale=call(RANDF,());duration=call(RNG,());selector=call(RNG,())
    args=(POSITION_TOKEN,VELOCITY_TOKEN,add(mul(scale,read(m,SYMBOLS['D_800A8114'])),read(m,SYMBOLS['D_800A8114'])),duration%21+35,m[e+0x2b],
        mul(read(m,e+0xa8),read(m,SYMBOLS['D_800A8118'])),selector%7+5,0,0x3f800000,0x3f800000,1,m[e+0xce],0,16,15,0,m[e+0xc],m[e+1])
    call(TRAIL,args,position,velocity)
    return m,calls,obs,0
class Machine(FactoryOracle):
    def __init__(self,words,c,entry=ENTRY,connected=None,arguments=None,raw=False):
        self.c=c;self.raw=raw;self.position=STACK+c.phase-(16 if raw else 20);self.velocity=self.position-12
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,connected=connected,arguments=(effect_address(c),0xabcd1234) if arguments is None else arguments)
        self.initial=dict(self.memory);self.calls=[];self.observations=[];self.counts={};self.code=TrackedCode(self.code,self)
        for r in(*range(1,29),30):self.r[r]=U(0x91827364+c.seed*0x10203+r*0x1020304)
        self.r[4:6]=(effect_address(c),0xabcd1234);self.r[0]=0;self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        if t==BURST:
            a=list(self.arguments(11));assert a[4]==self.position;a[4]=POSITION_TOKEN;pos=tuple(read(self.memory,self.position+4*i) for i in range(3));vel=()
        elif t==DIRECTION:
            assert self.r[7]==self.velocity;a=[self.f[12],self.f[14],self.r[6],VELOCITY_TOKEN];pos=vel=()
        elif t==TRAIL:
            a=list(self.arguments(18));assert a[:2]==[self.position,self.velocity];a[:2]=POSITION_TOKEN,VELOCITY_TOKEN
            pos=tuple(read(self.memory,self.position+4*i) for i in range(3));vel=tuple(read(self.memory,self.velocity+4*i) for i in range(3))
        else:assert t in(RANDF,RNG),hex(t);a=[];pos=vel=()
        self.calls.append((t,tuple(map(U,a))));self.observations.append((public(self.memory,self.c),pos,vel));self.events.append(('CALL',t,tuple(a)))
    def hook(self,t):
        self.counts[t]=self.counts.get(t,0)+1;n=self.counts[t];value=result(self.c,t,n)
        if t==DIRECTION:
            for i,v in enumerate(direction(self.c)):self.put(self.velocity+i*4,v,4)
        provider_effect(self.memory,self.c,t,len(self.calls))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(0xa5000000+r+self.c.seed*0x10000+len(self.calls))
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value;self.f[0]=value;self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify(self,expected):
        m,calls,obs,value=expected
        assert public(self.memory,self.c)==public(m,self.c),('Public memory',self.c)
        assert self.calls==calls,('Provider words',self.c,next(((j,a,b) for j,(a,b) in enumerate(zip(self.calls,calls)) if a!=b),None))
        assert self.observations==obs,('Provider snapshots',self.c,next((j for j,(a,b) in enumerate(zip(self.observations,obs)) if a!=b),None))
        assert self.r[2]==value,('Full-width return',self.c,self.r[2],value)
        assert self.f[20:]==self.before_f[20:]
        assert self.r[16:24]==self.before[16:24] and self.r[28]==self.before[28] and self.r[30]==self.before[30]
        assert self.r[29]==STACK+self.c.phase
def corpus():
    for seed in range(176):yield Case(seed,0xbf800000,0,seed%8,(seed&1)*8,seed%3==0)
    for y in(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345):
        for h in(0,0x3f800000,0x7f800000,0xff800000,0x7fc54321):yield Case(7,y,h,3,8,0)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v3.o','candidate-v10-owner.o','normalized-v14.o')]
def state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v16.json';assert not dest.exists();programs=streams();seen=[set(),set(),set()];cases=calls=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c);models=[]
        for j,w in enumerate(programs):
            m=first if j==0 else Machine(w,c,raw=j==1);m.run();m.verify(expected);seen[j]|=m.visits;models.append(m)
        assert state(models[0])==state(models[2]);cases+=1;calls+=len(expected[1])
    assert all(len(v)==137 for v in seen),[sorted(i for i in range(137) if ENTRY+4*i not in v) for v in seen]
    cuts=0
    for c in(Case(3,mutation=7),Case(17,mutation=3,phase=8,alias=1),Case(y=0x7fc12345)):
        limit=Machine(programs[0],c).run().all_accesses
        for cut in range(limit+1):
            models=[];outcomes=[]
            for w in(programs[0],programs[2]):
                m=Machine(w,c);m.cut=cut
                try:m.run();outcomes.append('return')
                except AccessBoundary:outcomes.append('cut')
                models.append(m)
            assert outcomes[0]==outcomes[1] and state(models[0])==state(models[1]);cuts+=1
    report=dict(passed=True,cases=cases,executions=cases*3,all_137_words_visited=True,provider_calls=calls,
        original_normalized_complete_state_and_fault_cut_pairs=cuts,all_public_bytes_and_provider_arguments_and_record_snapshots_equal=True,
        four_float_and_two_unsigned_RNG_calls_in_order=True,saved_GP_FP_and_full_width_zero_one_result=True,
        byte_fields_mutable_constants_and_effect_and_caller_home_alias_tested=True,raw_stack_pointer_values_canonicalized_by_explicit_roles=True,
        raw_precise_fault_equivalence_claimed=False,providers_explicit_contracts_not_transitive_gameplay=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
