"""Independent complete callback model with bounded mutating provider contracts."""
from tools.experiments.game_radial_burst_emitter_151b9cb0_match import *
from dataclasses import dataclass,replace,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
ENTRY,SPAWN,RETIRE=0x151B9CB0,0x151B9690,0x1516972C
RECORD,POSITION,MARK,CLOCK=0x30000,0x50000,0x70000,0x800BE9E4
U=lambda x:x&0xffffffff
H=lambda x:((x&65535)^32768)-32768
F=lambda x:floating(bits(x))
FIELDS=('x','y','z','verticalBase','verticalRange','speedBase','speedRange','packedHigh','size','burstCount','remaining')
@dataclass(frozen=True)
class Case:
    count:int=2
    position:int=0
    xyz:tuple=(bits(123.9),bits(-257.9),bits(65537.0))
    verticalBase:int=-3
    verticalRange:int=32767
    timer:int=300
    ticks:int=1
    mutation:int=0
    byte:int=0xE1
    phase:int=0
    seed:int=0
def corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=Case(seed=n,phase=(n&1)*8,**kw);n+=1;return c
    for byte in range(256):yield row(byte=byte,count=(0,1,3)[byte%3],position=byte&1,mutation=byte&63)
    for count,position,mutation in itertools.product((-32768,-1,0,1,2,5),(0,1),(0,1,2,4,8,15,31,63)):
        yield row(count=count,position=position,mutation=mutation,timer=(-32768,-1,0,1,32767)[n%5],ticks=(0,1,0x80000000,0xffffffff)[n%4])
    for base,span,position in itertools.product((-32768,-32767,-1,0,1,32766,32767),(-32768,-32767,-1,0,1,32766,32767),(0,1)):
        yield row(verticalBase=base,verticalRange=span,position=position,mutation=n%16)
    for timer,ticks in itertools.product((-32768,-1,0,1,32766,32767),(0,1,0x7fffffff,0x80000000,0xffffffff)):
        yield row(timer=timer,ticks=ticks,count=0)
    for axis,value in itertools.product(range(3),(0x7f800000,0xff800000,0x7fc12345,0x4f000000,0xcf000001)):
        xyz=list(Case().xyz);xyz[axis]=value;yield row(position=1,xyz=tuple(xyz),mutation=4)
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-1024,512)}
    for base,n in((RECORD,64),(POSITION,12),(MARK,8)):
        for i in range(n):m[base+i]=(i*29+c.seed*11+90)&255
    m[RECORD]=7;m[RECORD+1]=c.byte;m[RECORD+12]=c.byte;m[RECORD+20]=c.byte;m[RECORD+21]=c.byte
    put(m,RECORD+16,POSITION if c.position else 0)
    values=(32767,-32768,-1,c.verticalBase,c.verticalRange,32767,13,-32768,32767,c.count,c.timer)
    for i,v in enumerate(values):put(m,RECORD+22+2*i,v,2)
    for i,v in enumerate(c.xyz):put(m,POSITION+4*i,v)
    put(m,CLOCK,c.ticks);put(m,MARK,0);return m
def trunc(v):return U(math.trunc(v))if math.isfinite(v)and -2147483648.<=v<2147483648. else 0x80000000
def observe(m):return(data(m,RECORD,44),data(m,POSITION,12),read(m,CLOCK),read(m,MARK))
def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+512}
def effect(m,c,t,n,home=None):
    if t==RETIRE:
        put(m,MARK,RECORD)
        if c.mutation&32:m[RECORD]=0xFE
        return
    if c.mutation&1 and n==0:put(m,RECORD+40,0 if c.count>1 else 3,2)
    if c.mutation&2:
        m[RECORD+20]=(m[RECORD+20]+17)&255;m[RECORD+21]=(m[RECORD+21]+19)&255
        m[RECORD+1]=(m[RECORD+1]+23)&255;m[RECORD+12]=(m[RECORD+12]+29)&255
        for i,v in enumerate((-32768 if n&1 else 32767,32767 if n&1 else -32768,-1,17,-32768,32767)):
            put(m,RECORD+28+2*i,v,2)
    if c.mutation&4:
        for i,v in enumerate((bits(-999.),bits(999.),bits(42.))):put(m,POSITION+4*i,v)
        put(m,RECORD+16,0 if n&1 else POSITION)
        for i,v in enumerate((111,-222,333)):put(m,RECORD+22+2*i,v,2)
    if c.mutation&8:
        put(m,CLOCK,U(0x80000000+n));put(m,RECORD+42,32767 if n&1 else -32768,2)
    if c.mutation&16 and home is not None:put(m,home,0x87654321)
def reference(c,initial=None):
    m=dict(fixture(c)if initial is None else initial);calls=[];obs=[];p=read(m,RECORD+16)
    xyz=tuple(H(trunc(floating(read(m,p+4*i))))for i in range(3))if p else tuple(H(read(m,RECORD+22+2*i,2))for i in range(3))
    def emit(strong):
        base,span=H(read(m,RECORD+28,2)),H(read(m,RECORD+30,2))
        if strong:
            product=base*3;base=(abs(product)//2)*(-1 if product<0 else 1);span*=2
        a=tuple(map(U,(m[RECORD+20],m[RECORD+21],*xyz,-80,bits(0.),360,base,span,H(read(m,RECORD+32,2)),H(read(m,RECORD+34,2)),15,H(read(m,RECORD+36,2)),H(read(m,RECORD+38,2)),m[RECORD+12],m[RECORD+1])))
        calls.append((SPAWN,a));obs.append(observe(m));effect(m,c,SPAWN,len(calls)-1)
    i=0
    while i<H(read(m,RECORD+40,2)):
        assert i<32,'Unbounded fixture';emit(False);i+=1
    for i in range(4):emit(True)
    remaining=U(H(read(m,RECORD+42,2))-read(m,CLOCK))
    if signed(remaining)<0:
        calls.append((RETIRE,(RECORD,)));obs.append(observe(m));effect(m,c,RETIRE,len(calls)-1)
    else:put(m,RECORD+42,remaining,2)
    return m,calls,obs
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.observations=[]
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=entry,arguments=(RECORD,)if arguments is None else arguments,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and w&63==13:self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        return super().execute(w)
    def record_call(self,t):
        assert t in(SPAWN,RETIRE),hex(t);a=tuple(map(U,self.arguments(17 if t==SPAWN else 1)))
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observe(self.memory))
    def hook(self,t):
        effect(self.memory,self.case,t,len(self.calls)-1,self.target_home)
        for i in range(17 if t==SPAWN else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xDEADBEEF
def words():
    return(struct.unpack('>147I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(O/'candidate-v10-owner.o',FN),SYMBOLS)))
def verify(m,c):
    expected,calls,obs=reference(c);assert m.calls==calls,(c,'calls',m.calls,calls);assert m.observations==obs,(c,'observations')
    assert public(m.memory)==public(expected),(c,'memory')
    assert m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace,m.current_pc,m.delay_of)
def main():
    dest=O/'guest-v16.json';assert not dest.exists()and json.loads((O/'qualified-v15.json').read_bytes())['passed'];ws=words();assert ws[0]==ws[1];seen=set();count=0
    for c in corpus():
        ms=[]
        for w in ws:m=Machine(w,c);m.run();verify(m,c);ms.append(m)
        assert state(ms[0])==state(ms[1]);seen.update(ms[0].visits);count+=1
    missing=sorted((x-ENTRY)//4 for x in set(range(ENTRY,ENTRY+588,4))-seen);assert missing==[19,135],missing
    cuts=0
    for c in(Case(),Case(position=1,mutation=63,phase=8),Case(count=0,timer=-1)):
        good=Machine(ws[0],c);good.run()
        for i in range(good.all_accesses):
            ms=[]
            for w in ws:
                m=Machine(w,c);m.cut=i
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                ms.append(m)
            assert state(ms[0])==state(ms[1]);cuts+=1
    row=dict(passed=True,cases=count,executions=count*2,reachable_words=145,unreachable_duplicate_words=missing,complete147_words_literal_equal=True,frame=120,both_stack_phases=True,all256_texture_orientation_view_and_owner_bytes=True,changing_loop_counts_and_parameters_and_coordinate_snapshot_and_timer_wrap=True,all17_full_word_arguments_and_every_public_byte_and_observation_equal=True,arbitrary_opaque_return_ignored=True,all_saved_GPR_FPR_and_SP_preserved=True,fired_access_cuts=cuts,original_raw_complete_states_and_cut_prefixes_equal=True,invalid_float_conversions_and_argument_home_interference_guest_only=True,deep_provider_bodies_and_hardware_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
