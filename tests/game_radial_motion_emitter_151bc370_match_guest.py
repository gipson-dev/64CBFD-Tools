"""Complete original/raw/normalized execution against a separate semantic model."""
from tools.experiments.game_radial_motion_emitter_151bc370_match import *
from dataclasses import dataclass,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
ENTRY=0x151BC370;INT=0x150ADA20;FLOAT=0x150ADA68;POLAR=0x15143794;EMIT=0x151A26EC
NAMES=('D_800AA834','D_800AA838','D_800AA83C','D_800AA840','D_800AA844','D_800BE9A8')
DEFAULT=(0x3c23d70a,0x3a83126f,0x44832000,0xc47f8000,0x3a83126f,0x3f800000)
PATTERNS=(0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x7fa54321,0xffffffff,0x3f800000)
EDGES=(0,1,64,65,66,200,201,202,255,256,0x7fffffff,0x80000000,0xffffffff,0xfffffffe)
U=lambda n:n&0xffffffff
add=lambda a,b:bits(floating(a)+floating(b))
mul=lambda a,b:bits(floating(a)*floating(b))
neg=lambda a:a^0x80000000
@dataclass(frozen=True)
class Case:
    seed:int=0; mutation:int=0; alias:int=0; phase:int=0

def state(c):return 0x30000 if not c.alias else SYMBOLS['D_800AA838']-9
def args(c):
    positions=tuple(PATTERNS[(c.seed+j*3)%len(PATTERNS)] for j in range(3))
    motion=tuple(bits((0.,-0.,1.,-2.5,0.125,-128.,8192.)[(c.seed+j)%7]) for j in range(3))
    return (*positions,*motion,state(c))
def public_addresses(c):
    return sorted(set([SYMBOLS[n]+j for n in NAMES for j in range(4)]+[state(c)+j for j in range(32)]))
def public_bytes(m,c):return bytes(m[p] for p in public_addresses(c))
def observation(m,c):return tuple(read(m,SYMBOLS[n]) for n in NAMES)+tuple(m[state(c)+j] for j in range(32))
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in public_addresses(c)})
    for n,v in zip(NAMES,DEFAULT):put(m,SYMBOLS[n],v)
    return m
def effect(m,c,ordinal):
    if c.mutation:
        v=(0.015625,0.001953125,512.,-256.,0.00390625,0.5)
        for j,n in enumerate(NAMES):put(m,SYMBOLS[n],bits(v[j]*(1+(c.seed+ordinal+j)%4)))
        m[state(c)+12]=(c.seed+ordinal*19)&255;m[state(c)+1]=(c.seed*13+ordinal*7)&255
def returned(c,kind,occurrence):
    if kind==INT:return U(EDGES[(c.seed+occurrence*3)%len(EDGES)] ^ (0 if c.seed<128 else c.seed*0x1020304))
    if kind==FLOAT:return bits(((c.seed*17+occurrence*11)%129-32)/128.)
    assert kind==EMIT;return U((0,0xffffffff,0x80000000,0x7fffffff,c.seed*0x1020304)[c.seed%5])
def polar(c,a):
    # Explicit provider contract, independent of the root's implementation.
    return (mul(bits((a[0]&255)/256.),a[2]),mul(bits(a[1]/64.),a[2]),bits((c.seed%33-16)*0.125))

def reference(initial,c,arguments=None,home=None):
    m=dict(initial);a=args(c) if arguments is None else arguments;home=STACK+c.phase if home is None else home
    calls=[];observations=[];counts={INT:0,FLOAT:0,EMIT:0};position=a[:3]
    def call(t,params=()):
        calls.append((t,tuple(params)));observations.append(observation(m,c));effect(m,c,len(calls))
        if t==POLAR:return polar(c,params)
        counts[t]+=1;return returned(c,t,counts[t])
    first=call(INT);second=call(INT);noise=call(FLOAT)
    direction=call(POLAR,(first&255,second%65-32,mul(mul(noise,bits(1680.)),read(m,SYMBOLS[NAMES[0]])),1))
    noise=call(FLOAT)
    scale=mul(add(mul(noise,bits(202.)),bits(208.)),read(m,SYMBOLS[NAMES[1]]))
    clock=read(m,SYMBOLS[NAMES[5]])
    direction=tuple(add(v,mul(mul(neg(d),clock),scale)) for v,d in zip(direction,a[3:6]))
    firstNoise=call(FLOAT);secondNoise=call(FLOAT);first=call(INT);second=call(INT)
    p=mul(add(mul(firstNoise,read(m,SYMBOLS[NAMES[2]])),read(m,SYMBOLS[NAMES[3]])),read(m,SYMBOLS[NAMES[4]]))
    q=add(mul(secondNoise,bits(124.)),bits(202.))
    result=call(EMIT,(1,2,3,bits(1.),p,q,(first&15)+20,second%201+55,15,15,0,0xffffffff,203,0,0,m[a[6]+12],m[a[6]+1],*position,0,0,0,*direction))
    return m,calls,observations,result

class Machine(FactoryOracle):
    def __init__(self,words,c):
        a=args(c);super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(0,0,*a[2:]))
        self.c=c;self.f[12],self.f[14]=a[:2];self.counts={INT:0,FLOAT:0,EMIT:0};self.initial=dict(self.memory)
        self.code=TrackedCode(self.code,self);self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.dispatched_word=w;self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        assert t in(INT,FLOAT,POLAR,EMIT),hex(t)
        if t==POLAR:
            a=self.arguments(4);assert a[3]==self.r[29]+0x78
            params=(U(a[0]),U(a[1]),U(a[2]),1)
            params=(params[0],((params[1]&65535)^32768)-32768,*params[2:])
        elif t==EMIT:
            a=tuple(map(U,self.arguments(17)));assert a[:3]==(self.r[29]+0x84,self.r[29]+0x6c,self.r[29]+0x78)
            params=(1,2,3,*a[3:],*(read(self.memory,p+4*j) for p in a[:3] for j in range(3)))
        else:params=()
        self.calls.append((t,params));self.observations.append(observation(self.memory,self.c));self.events.append(('CALL',t,params))
    def hook(self,t):
        effect(self.memory,self.c,len(self.calls));params=self.calls[-1][1]
        if t==POLAR:
            for j,v in enumerate(polar(self.c,params)):put(self.memory,self.r[29]+0x78+4*j,v)
            value=0xdeadbeef
        else:self.counts[t]+=1;value=returned(self.c,t,self.counts[t])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==FLOAT:self.f[0]=value
        else:self.r[2]=value
    def verify(self):
        m,calls,obs,result=reference(self.initial,self.c)
        assert public_bytes(self.memory,self.c)==public_bytes(m,self.c),('Public bytes',self.c)
        assert self.calls==calls,('Calls',self.c,self.calls,calls)
        assert self.observations==obs,('Observations',self.c)
        assert U(self.r[2])==result,('Return',self.c,hex(self.r[2]),hex(result))
        assert self.f[20:]==self.before_f[20:]
def corpus():
    for seed in range(512):yield Case(seed,seed&1,(seed//2)&1,(seed&1)*8)
def streams():
    return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v21.o','candidate-v19-owner.o','normalized-v21.o')]
def fullstate(m):return (dict(m.memory),m.r,m.f,m.calls,m.observations,m.trace,m.events,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v25.json';assert not dest.exists();programs=streams();coverage=[set(),set(),set()];total=0
    for c in corpus():
        machines=[]
        for j,ws in enumerate(programs):
            m=Machine(ws,c).run();m.verify();coverage[j]|=m.visits;machines.append(m)
        x,y,z=machines
        assert (x.memory,x.r,x.f,x.calls,x.observations,x.hi,x.lo)==(y.memory,y.r,y.f,y.calls,y.observations,y.hi,y.lo)==(z.memory,z.r,z.f,z.calls,z.observations,z.hi,z.lo)
        assert fullstate(x)==fullstate(z)
        total+=1
    cuts=0
    for c in(Case(),Case(333,1,1,8)):
        complete=Machine(programs[0],c).run();complete.verify()
        for cut in range(complete.all_accesses+1):
            machines=[];outcomes=[]
            for ws in(programs[0],programs[2]):
                m=Machine(ws,c);m.cut=cut
                try:m.run();outcomes.append('return')
                except AccessBoundary:outcomes.append('cut')
                machines.append(m)
            assert outcomes[0]==outcomes[1] and fullstate(machines[0])==fullstate(machines[1]);cuts+=1
    result=dict(passed=True,cases=total,executions=total*3,root_words_visited=[len(s) for s in coverage],
        independent_reference_all_17_emitter_words_and_three_vectors=True,complete_public_bytes_call_snapshots_and_integer_result=True,
        saved_GP_FP_and_full_private_memory_equal=True,all_position_bits_including_sNaNs_copied_without_arithmetic=True,
        bounded_finite_arithmetic_RNE_model=True,mutable_globals_and_state_alias=True,arbitrary_injected_integer_provider_result=True,
        original_normalized_access_cut_pairs=cuts,raw_fault_prefix_equivalence_claimed=False,
        providers_are_adversarial_contracts_not_transitive_gameplay=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
