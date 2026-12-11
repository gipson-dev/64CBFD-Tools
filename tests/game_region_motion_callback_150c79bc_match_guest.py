"""Concrete callback oracle with live context replacement and modular gates."""
from tools.tests.game_region_motion_callback_150c79bc_match_objects import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
U=lambda x:x&0xffffffff
F=lambda x:floating(bits(x))
BASE,GATE,CX,CZ=0x800DBFF0,0x800887F4,0x800A04D0,0x800A04D4
CONTEXTS=(0x30000,0x60000);RNG=0x150ADA20;COS,SIN=0x150489B0,0x15048A40;TRANS,STOP,SPAWN=0x1000D96C,0x1000DE1C,0x15179FE0
COUNTS={TRANS:3,STOP:2,RNG:0,COS:1,SIN:1,SPAWN:11}
@dataclass(frozen=True)
class Case:
    view:int=0
    xyz:tuple=(bits(-2418.),bits(1582.),bits(1775.))
    flag:int=0
    draws:tuple=(0x12340000,899,255,65535)
    trig:tuple=(bits(.5),bits(-.5))
    mutation:int=0
    phase:int=0
    seed:int=0

def corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=Case(seed=n,phase=(n%2)*8,**kw);n+=1;return c
    for x,z,y,flag in itertools.product((0,899,900,1199,1200,46341), (0,1,-899), (1582.,1583.,2300.9,2301.,2500.),(0,1,0xffffffff)):
        yield row(xyz=tuple(map(bits,(-2418.+x,y,1775.+z))),flag=flag,mutation=n%32)
    for v in range(256):
        yield row(draws=(v<<24,0x80000000+v,v,32768+v),mutation=v,view=v%4)
    for value in(0,1,8191,8192,65535,0x80001fff,0xffff2000,0xffffffff):
        yield row(draws=(value,0xffffffff,0x12340080,value),mutation=31)
    for value in(0,1,899,900,901,0x7fffffff,0x80000000,0xffffffff):yield row(draws=(0,value,1,32767))
    for value in(0,1,32767,32768,65535,0xffffffff):yield row(draws=(0,17,0xffffffff,value))
    for mutation,flag,y in itertools.product(range(32),(0,1),(2500.,1000.)):
        yield row(mutation=mutation,flag=flag,xyz=tuple(map(bits,(-2418.,y,1775.))))
    for view in(3,0xffffffff,0x80000000,0x12340001):yield row(view=view,mutation=255)
    special=(0,0x80000000,1,0x80000001,0x4EFFFFFF,0x4F000000,0xCF000000,0x7F800000,0xFF800000,0x7FC12345)
    for axis,value in itertools.product(range(3),special):
        xyz=list(Case().xyz);xyz[axis]=value;yield row(xyz=tuple(xyz),flag=1)
    for axis,value in itertools.product(range(2),special):
        trig=list(Case().trig);trig[axis]=value;yield row(trig=tuple(trig),mutation=15)

def address(base,view):return U(base+U(view*0x9a0))
def vector(m,p):return tuple(read(m,p+a)for a in(0x2f8,0x2fc,0x300))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for base in CONTEXTS:
        at=address(base,c.view)
        for i in range(-32,40):m[U(at+0x2f8+i)]=(i*29+c.seed*11+90)&255
        for a,v in zip((0x2f8,0x2fc,0x300),c.xyz):put(m,U(at+a),v)
    for p,v in((BASE,CONTEXTS[0]),(GATE,c.flag),(CX,bits(-2418.)),(CZ,bits(1775.))):put(m,p,v)
    return m
def observe(m,c):return(read(m,BASE),read(m,GATE),read(m,CX),read(m,CZ),*(v for base in CONTEXTS for v in vector(m,address(base,c.view))))
def effect(m,c,t,n,home):
    if c.mutation&1 and n==0:
        put(m,BASE,CONTEXTS[1])
        for base in CONTEXTS:
            p=address(base,c.view);put(m,U(p+0x2f8),bits(12345.));put(m,U(p+0x300),bits(-23456.))
    if c.mutation&2 and t in(TRANS,STOP):
        for base in CONTEXTS:put(m,U(address(base,c.view)+0x2fc),bits(1582.5 if n==1 else 2600.))
    if c.mutation&4 and t==RNG:put(m,CX,bits(-2400.+n));put(m,CZ,bits(1800.-n))
    if c.mutation&8 and t in(COS,SIN):put(m,CX,bits(-2410.+n));put(m,CZ,bits(1780.-n))
    if c.mutation&16:put(m,GATE,U(0x87650000+n))
    if c.mutation&32:put(m,home,0xabcdef01)
    if c.mutation&64:
        for i in range(max(4,COUNTS[t])):put(m,home-96+4*i,U(0xb5000000+i+n))
    if c.mutation&128 and t==RNG:
        for base in CONTEXTS:
            p=address(base,c.view)
            for a,v in((0x2f8,99.),(0x2fc,9000.),(0x300,-99.)):put(m,U(p+a),bits(v))
def trunc(v):return U(math.trunc(v))if math.isfinite(v)and -2147483648.<=v<2147483648. else 0x80000000
def narrow(v):return U(((v&65535)^32768)-32768)
def public(m):return{a:v for a,v in m.items()if not STACK-512<=a<STACK+256}
def reference(c,initial):
    m=dict(initial);calls=[];obs=[];draw=0
    def call(t,a=()):
        nonlocal draw
        a=tuple(map(U,a));calls.append((t,a));obs.append(observe(m,c));value=0
        if t==RNG:value=c.draws[draw];draw+=1
        if t in(COS,SIN):value=c.trig[t==SIN]
        effect(m,c,t,len(calls)-1,STACK+c.phase);return value
    p=address(read(m,BASE),c.view);xx,yy,zz=vector(m,p)
    x=U(trunc(floating(xx))+2418);y=trunc(floating(yy));z=U(trunc(floating(zz))-1775)
    distance=signed(U(x*x+z*z))
    if signed(U(y-2500))>=-199 and distance<1440000:
        if read(m,GATE)==0:
            call(TRANS,(95,15,6));call(STOP,(16,4));put(m,GATE,1);y=trunc(floating(read(m,U(address(read(m,BASE),c.view)+0x2fc))))
    elif read(m,GATE)!=0:
        call(TRANS,(15,95,4));call(TRANS,(16,0,3));put(m,GATE,0);y=trunc(floating(read(m,U(address(read(m,BASE),c.view)+0x2fc))))
    if signed(U(y-1583))<0 and distance<810000 and(call(RNG)&65535)<8192:
        radius=call(RNG)%900;angle=call(RNG)&255
        f=floating(call(COS,(angle,)));x=trunc(F(F(f*F(float(radius)))+floating(read(m,CX))))
        f=floating(call(SIN,(angle,)));z=trunc(F(F(f*F(float(radius)))+floating(read(m,CZ))))
        variant=trunc(F(F(float((call(RNG)&65535)*2))*F(1./65536.)))&255
        call(SPAWN,(variant,narrow(x),1583,narrow(z),7,1200,37,10,30,3,8))
    return m,calls,obs

class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,arguments=None,connected=None):
        self.draw=0;self.observations=[]
        super().__init__(words,dict(fixture(c)if initial is None else initial),c,entry=entry,arguments=(c.view,)if arguments is None else arguments,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and w&63==13:self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        return super().execute(w)
    def record_call(self,t):
        assert t in COUNTS,hex(t);a=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observe(self.memory,self.case))
    def hook(self,t):
        value=0
        if t==RNG:value=self.case.draws[self.draw];self.draw+=1
        if t in(COS,SIN):value=self.case.trig[t==SIN]
        effect(self.memory,self.case,t,len(self.calls)-1,self.target_home)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if t in(COS,SIN):self.f[0]=value
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.events,m.trace,m.current_pc,m.delay_of)
def variants():return(struct.unpack('>181I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v26-generated.o',FN),SYMBOLS)))
def verify(m,c):
    expected,calls,obs=reference(c,fixture(c));assert m.calls==calls,(c,'calls',m.calls,calls);assert m.observations==obs,(c,'observations')
    assert public(m.memory)==public(expected),(c,'public bytes');assert m.r[16:24]==m.before_r[16:24]and m.f[20:]==m.before_f[20:]and m.r[29]==m.before_r[29]
def main():
    dest=O/'guest-v28.json';assert not dest.exists();ws=variants();seen=set();count=0
    for c in corpus():
        ms=[]
        for w in ws:m=Machine(w,c);m.run();verify(m,c);ms.append(m)
        assert state(ms[0])==state(ms[2]);seen.update(ms[0].visits);count+=1
    missing=sorted((x-ENTRY)//4 for x in set(range(ENTRY,ENTRY+724,4))-seen);assert missing==[144,145,146,147],missing
    cuts=0
    for c in(Case(),Case(flag=1,mutation=255,phase=8),Case(xyz=tuple(map(bits,(-2418.,2500.,1775.))),mutation=255)):
        good=Machine(ws[0],c);good.run()
        for i in range(good.all_accesses):
            ms=[]
            for w in(ws[0],ws[2]):
                m=Machine(w,c);m.cut=i
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                ms.append(m)
            assert state(ms[0])==state(ms[1]);cuts+=1
    row=dict(passed=True,cases=count,executions=count*3,reachable_words=177,unreachable_unsigned_conversion_arm_words=missing,all256_angle_bytes_and_mutation_masks=True,modular_squared_distance_and_height_wrap_cases=True,raw_original_and_padded_public_bytes_calls_and_observations_equal=True,original_padded_full_memory_register_and_access_cut_states_equal=True,fired_access_cut_sets=cuts,raw_private_home_and_dead_register_differences_explicit=True,invalid_float_conversions_and_sparse_indices_guest_only=True,helper_implementations_and_FCSR_or_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
