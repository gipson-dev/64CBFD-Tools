"""Whole-leaf concrete IEEE correspondence, public aliases and callback effects.

The concrete FP primitive is masked SSE binary32, not R4300 hardware exception
emulation. The separate closed proof treats FP results/FCSR parametrically.
Only the common external angle helper is opaque; its operands and effects are
recorded. No claim of executing that original helper is made.
"""
from dataclasses import dataclass,replace
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import itertools,json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_angle_pair_15038468_programs import ENTRY, ANGLE, COEFFICIENT, streams
from tools.tests import game_angle_pair_15038468_fp32 as fp32
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating=fp32.bits,fp32.floating
U=lambda n:n&0xffffffff
OUT=0x50000;FIRST=OUT;SECOND=OUT+32
class AccessBoundary(Exception):pass
class SparseFault(Exception):pass
@dataclass(frozen=True)
class Case:
    mode:int=0;x:int=bits(3.);y:int=bits(4.);z:int=bits(5.)
    first:int=bits(181.);second:int=bits(17.);coefficient:int=bits(1.)
    returns:tuple=(bits(181.),bits(17.));alias:int=0;effects:int=0;phase:int=0;seed:int=0;fcsr:int=0
def pointers(c):
    h=STACK+c.phase
    return[(FIRST,SECOND),(FIRST,FIRST),(COEFFICIENT,SECOND),(FIRST,COEFFICIENT),(COEFFICIENT,COEFFICIENT),(SECOND,FIRST),(h+16,SECOND),(FIRST,h+20),(h+16,h+16),(h,h+4)][c.alias]
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-512,512)}
    for i in range(16):put(m,OUT+4*i,0x3f000000+c.seed*31+i)
    for i in range(-8,12):m[COEFFICIENT+i]=0xa5
    put(m,FIRST,c.first);put(m,SECOND,c.second);put(m,COEFFICIENT,c.coefficient)
    return m
def args(c):return(*pointers(c),c.x,c.y,c.z,U(c.mode))
def public(memory,c):
    # Fixed typed public float storage, plus explicit guest-only incoming-home
    # aliases. The unpassed callee frame remains private.
    result={a:v for a,v in memory.items()if not STACK+c.phase-512<=a<STACK+c.phase+512}
    if c.alias>=6:
        for a in range(STACK+c.phase,STACK+c.phase+24):result[a]=memory[a]
    return result
def snapshot(memory):return tuple(memory.get(OUT+i,-1)for i in range(64))+tuple(memory.get(COEFFICIENT+i,-1)for i in range(4))
def callback_effect(memory,c,ordinal,home,outputs):
    if c.effects&1:put(memory,COEFFICIENT,bits(float(ordinal+1)))
    if c.effects&2:
        put(memory,outputs[0],bits(float(ordinal+1)))
        put(memory,outputs[1],bits(float(-ordinal-2)))
    if c.effects&4:
        put(memory,home+16,bits(float(19+ordinal)));put(memory,home+20,0x87650000+ordinal)
def callback_fcsr(fcsr,c,ordinal):
    if c.effects&8:
        rm=((fcsr&3)+ordinal)&3
        return((fcsr&~(3|0x3f000|0x800000))|rm|0x1004|(0x800000 if ordinal&1 else 0))
    return fcsr
def reference(initial,c):
    memory=dict(initial);fcsr=c.fcsr;fp_events=[];trace=[];calls=[];observations=[];sse_flags=0
    first,second=pointers(c)
    def load(p):
        value=read(memory,p);trace.append(('R',p,4,value));return value
    def store(p,value):put(memory,p,value);trace.append(('W',p,4,U(value)))
    def calculate(fn,a,b=0):
        nonlocal fcsr,sse_flags
        value,flags=fp32.operation(a,b,fn,fcsr&3);sse_flags|=flags
        operands=(a,)if fn in(4,7)else(a,b);fp_events.append((fn,*operands))
        if fn!=7:fcsr=fp32.update_fcsr(fcsr,flags,bool(value)if fn==60 else None)
        return value
    def call(a,b):
        nonlocal fcsr
        calls.append((ANGLE,(a,b)));ordinal=len(calls)
        observations.append((snapshot(memory),fcsr))
        callback_effect(memory,c,ordinal,STACK+c.phase,(first,second))
        fcsr=callback_fcsr(fcsr,c,ordinal)
        return c.returns[ordinal-1]
    if c.mode in (0,1,2,3):
        a,b=(c.x,c.z)if c.mode==0 else(calculate(7,c.z),c.x)if c.mode==1 else(c.z,calculate(7,c.x))if c.mode==2 else(c.z,calculate(7,c.y))
        result=call(a,b)
        square=calculate(2,c.y,c.y)if c.mode==3 else calculate(2,c.x,c.x)
        store(first,result)
        a=calculate(7,c.x)if c.mode==3 else c.y
        other=calculate(2,c.z,c.z);total=calculate(0,square,other);length=calculate(4,total)
        store(second,call(a,length))
    factor=load(COEFFICIENT)
    store(first,calculate(2,load(first),factor))
    store(second,calculate(2,load(second),factor))
    value=load(first)
    if calculate(60,bits(180.),value):store(first,calculate(1,value,bits(360.)))
    value=load(second)
    if calculate(60,bits(180.),value):store(second,calculate(1,value,bits(360.)))
    return dict(memory=memory,public=public(memory,c),calls=calls,observations=observations,fcsr=fcsr,fp_events=fp_events,public_trace=trace,sse_flags=sse_flags)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,arguments=None,entry=ENTRY,connected=None):
        self.c=c;self.outputs=pointers(c);self.leaf_home=STACK+c.phase
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=args(c)if arguments is None else arguments,connected=connected)
        self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.fp_events=[];self.call_observations=[];self.helper_count=0
        self.f[:20]=[0x3f000000+c.seed*31+i for i in range(20)]
        self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def access(self):
        if self.own_instruction:
            if self.all_accesses==self.cut:raise AccessBoundary
            self.all_accesses+=1
    def get(self,p,n):
        if self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('R',p,n))
        return super().get(p,n)
    def put(self,p,value,n):
        if getattr(self,'recording',False)and self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('W',p,n))
        return super().put(p,value,n)
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,4,7,60):
            a,b=self.f[fs],self.f[ft];result,flags=fp32.operation(a,b,fn,self.fcsr&3)
            operands=(a,)if fn in(4,7)else(a,b);self.fp_events.append((fn,*operands))
            if fn==60:self.condition=bool(result)
            else:self.f[fd]=result
            if fn!=7:self.fcsr=fp32.update_fcsr(self.fcsr,flags,self.condition if fn==60 else None)
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        if t==ENTRY:
            actual=tuple(map(U,self.arguments(6)));self.calls.append((t,actual));self.events.append(('CALL',t,actual))
            self.outputs=actual[:2];self.leaf_home=self.r[29]
        else:
            assert t==ANGLE,hex(t)
            actual=(self.f[12],self.f[14]);self.calls.append((t,actual));self.events.append(('CALL',t,actual));self.helper_count+=1
            self.call_observations.append((snapshot(self.memory),self.fcsr))
    def hook(self,t):
        assert t==ANGLE
        callback_effect(self.memory,self.c,self.helper_count,self.leaf_home,self.outputs)
        self.fcsr=callback_fcsr(self.fcsr,self.c,self.helper_count);self.condition=bool(self.fcsr&0x800000)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+self.helper_count*0x100
        self.f[:20]=[0x3f000000+j+self.helper_count*31 for j in range(20)]
        self.f[0]=self.c.returns[self.helper_count-1];self.hi=0xa5000010+self.helper_count;self.lo=0xa5000011+self.helper_count
def state(m,full=False):
    return(m.memory,m.r,m.f if full else(m.f[:2],m.f[20:]),m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.trace,m.fp_events)
def check(words,c):
    m=Oracle(words,c).run();wanted=reference(m.initial,c)
    assert public(m.memory,c)==wanted['public'],(c,'public')
    assert m.calls==wanted['calls']and m.call_observations==wanted['observations'],(c,'calls')
    assert m.fcsr==wanted['fcsr']and m.fp_events==wanted['fp_events'],(c,'FP events or modeled status',m.fcsr,wanted['fcsr'])
    own_public=[e for e in m.trace if not STACK+c.phase-56<=e[1]<STACK+c.phase]
    # Incoming argument reads precede all semantics. Remove exactly those
    # original mode/z home loads; later alias reads from those cells remain.
    prefix=0
    for event in own_public:
        if event[0]=='R'and event[1]in(STACK+c.phase+16,STACK+c.phase+20):prefix+=1
        else:break
    assert own_public[prefix:]==wanted['public_trace'],(c,'ordered own public accesses',own_public[prefix:],wanted['public_trace'])
    assert m.r[29]==STACK+c.phase
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    vectors=[tuple(map(bits,v))for v in[(3.,4.,5.),(0.,0.,0.),(-0.,0.,-0.),(1.,1.,1.),(1e-20,-2e-20,1e-20),(1e10,-1e10,1e10)]]
    pairs=[tuple(map(bits,v))for v in[(181.,17.),(180.,180.),(-181.,181.),(540.,-540.),(.125,-.75),(0.,-0.)]]
    factors=[bits(v)for v in(1.,57.2957763671875,-1.,2.,0.,.5)]
    rows=[]
    for i,(mode,rm,alias,effects)in enumerate(itertools.product((0,1,2,3,4,0xffffffff),range(4),range(6),range(4))):
        x,y,z=vectors[i%len(vectors)];a,b=pairs[(i//4)%len(pairs)]
        rows.append(Case(mode=mode,x=x,y=y,z=z,first=a,second=b,coefficient=factors[(i//7)%len(factors)],returns=(a,b),alias=alias,effects=effects,phase=8*(i&1),seed=i%7,fcsr=rm|(0x800000 if i&1 else 0)))
    for mode,rm,alias,effects in itertools.product((0,1,2,3,4,0xffffffff),range(4),range(6,10),(0,4,5)):
        rows.append(Case(mode=mode,alias=alias,effects=effects,fcsr=rm,phase=8*(mode&1)))
    around=(0x4333ffff,0x43340000,0x43340001,0xc3340001,0,0x80000000,0x7f7fffff)
    for mode,rm,alias,first in itertools.product((0,4),range(4),range(6),around):
        rows.append(Case(mode=mode,fcsr=rm,alias=alias,first=first,second=bits(181.),returns=(first,bits(181.))))
    for mode,rm in itertools.product((0,3,4),range(4)):
        rows.append(Case(mode=mode,fcsr=rm,effects=11,coefficient=bits(57.2957763671875)))
    return rows
def main():
    target_packet.prepare()
    fp32.prepare();programs=streams();coverage=set();count=0
    for c in cases():
        ms=[check(w,c)for w in programs]
        assert state(ms[0])==state(ms[1]),(c,'raw correspondence')
        assert state(ms[0],True)==state(ms[2],True),(c,'normalized full-state equality')
        coverage|=ms[0].visits;count+=1
    assert coverage==set(range(ENTRY,ENTRY+440,4)),sorted(set(range(ENTRY,ENTRY+440,4))-coverage)
    q=dict(cases=count,streams=3,executions=count*3,all110_reachable_words_executed=True,mode_values=[0,1,2,3,4,0xffffffff],rounding_modes=4,public_alias_classes=10,callback_coefficient_output_home_and_rounding_effects=True,raw_complete_memory_all_GPRs_V0_F0_F1_preserved_FPRs_modeled_FCSR_CC_HI_LO_calls_and_ordered_accesses_equal=True,normalized_literal_complete_register_state_equal=True,FP_backend='masked SSE binary32 with per-op environment restoration',R4300_hardware_trap_or_NaN_denormal_validation_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
