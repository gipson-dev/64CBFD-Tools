"""Original/raw/normalized rebound callback against an independent reference."""
from tools.experiments.game_ground_rebound_effect_151389a8_match import *
from dataclasses import dataclass,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
ENTRY=0x151389A8;FLOAT=0x150ADA68;INT=0x150ADA20;EMIT=0x151D9B8C
NAMES=('D_800A486C','D_800A4870');DEFAULT=(0x41cb3333,0x421f3333)
FIELDS=(0x10,0x14,0x18,0x1c,0x2c,0x30,0x38,0x3c,0x40,0x44,0x48,0x4c,0x50,0x54,0x58,0x5c,0x60)
PATTERNS=(0,0x80000000,1,0x80000001,0x3f800000,0x7f800000,0xff800000,0x7fc12345,0x7fa54321,0xffffffff,0x7f7fffff,0xff7fffff)
MODES=(0,0x80000000,0x3f800000,0x40000000,0x40400000,0x7fc12345,0x7fa54321,0x7f800000,0xff800000)
VERTICAL=(-8.,-4.000001,-4.,-3.999999,-0.,0.,3.999999,4.,4.000001,8.)
DAMPING=(1.,0.5,-1.,0.,-0.,-0.25,2.)
EDGES=(0,1,100,101,102,200,201,0x7fffffff,0x80000000,0xffffffff,0xfffffffe)
U=lambda n:n&0xffffffff
add=lambda a,b:bits(floating(a)+floating(b))
mul=lambda a,b:bits(floating(a)*floating(b))
@dataclass(frozen=True)
class Case:
    seed:int=0;mutation:int=0;alias:int=0;phase:int=0;mode:int=0;vertical:int=0;damping:int=0
def state(c):return 0x30000 if not c.alias else SYMBOLS[NAMES[0]]-0x18
def arguments(c):
    return (state(c),*(PATTERNS[(c.seed+j*3)%len(PATTERNS)] for j in range(3)),bits((c.seed%33-16)*0.25),U(0x80000000+c.seed*0x1020304))
def public_addresses(c):return sorted(set([state(c)+i for i in range(-16,0x160)]+[SYMBOLS[n]+i for n in NAMES for i in range(4)]))
def public_bytes(m,c):return bytes(m[p] for p in public_addresses(c))
def observation(m,c):return tuple(read(m,SYMBOLS[n]) for n in NAMES)+tuple(m[state(c)+i] for i in range(-16,0x160))
def fixture(c):
    p=state(c);m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    m.update({q:(q*29+c.seed*11+90)&255 for q in public_addresses(c)})
    for off,v in((0x10,2.),(0x14,DAMPING[c.damping]),(0x18,3.),(0x1c,5.),(0x3c,-7.),(0x48,VERTICAL[c.vertical]),(0x44,1.25),(0x4c,-2.5),(0x50,0.125),(0x54,-0.25),(0x58,0.5),(0x5c,-0.75)):put(m,p+off,bits(v))
    for off,v in((0x30,MODES[c.mode]),(0x2c,PATTERNS[c.seed%len(PATTERNS)]),(0x38,PATTERNS[(c.seed+3)%len(PATTERNS)]),(0x40,PATTERNS[(c.seed+7)%len(PATTERNS)]),(0x60,U(0xffffffff^(c.seed*0x1020304)))):put(m,p+off,v)
    m[p+1]=(c.seed*13+7)&255;m[p+12]=(c.seed*19)&255
    for n,v in zip(NAMES,DEFAULT):put(m,SYMBOLS[n],v)
    return m
def effect(m,c,ordinal):
    if c.mutation:
        p=state(c)
        for off,v in((0x18,(c.seed+ordinal)%9+0.5),(0x1c,(c.seed*3+ordinal)%7+0.25),(0x30,2. if ordinal&1 else 0.),(0x2c,17.+ordinal),(0x38,99.),(0x40,-99.)):put(m,p+off,bits(v))
        put(m,SYMBOLS[NAMES[0]],bits(16.+ordinal));put(m,SYMBOLS[NAMES[1]],bits(32.+ordinal*2))
        m[p+12]=(c.seed+ordinal*19)&255;m[p+1]=(c.seed*13+ordinal*7)&255
def returned(c,t,occurrence):
    if t==FLOAT:return bits(((c.seed*17)%129-32)/128.)
    assert t==INT;return U(EDGES[(c.seed+occurrence*3)%len(EDGES)] ^ (0 if c.seed<128 else c.seed*0x1020304))
def reference(initial,c,args=None):
    m=dict(initial);a=arguments(c) if args is None else args;p=a[0];calls=[];obs=[];counts={FLOAT:0,INT:0}
    damping=read(m,p+0x14)
    vx=mul(read(m,p+0x44),damping);vy=mul(read(m,p+0x48),damping^0x80000000);vz=mul(read(m,p+0x4c),damping)
    rotations=tuple(mul(read(m,p+off),damping) for off in(0x50,0x54,0x58));height=add(read(m,p+0x10),a[4])
    put(m,p+0x48,vy);put(m,p+0x3c,height);put(m,p+0x44,vx);put(m,p+0x4c,vz)
    for off,v in zip((0x50,0x54,0x58),rotations):put(m,p+off,v)
    if floating(vy&0x7fffffff)<4.:
        put(m,p+0x44,0);put(m,p+0x60,read(m,p+0x60)&0xffffff96)
        for off in(0x48,0x4c,0x50,0x54,0x58,0x5c):put(m,p+off,0)
    if floating(read(m,p+0x30))==2.:return m,calls,obs,1
    point=(read(m,p+0x38),a[4],read(m,p+0x40));kind=int(floating(read(m,p+0x30))!=0.)
    def call(t,params=()):
        calls.append((t,tuple(params)));obs.append(observation(m,c));effect(m,c,len(calls))
        if t!=EMIT:counts[t]+=1;return returned(c,t,counts[t])
    noise=call(FLOAT);first=call(INT);second=call(INT)
    randomized=add(mul(noise,read(m,SYMBOLS[NAMES[0]])),read(m,SYMBOLS[NAMES[1]]))
    average=mul(add(read(m,p+0x18),read(m,p+0x1c)),bits(0.5));size=mul(randomized,average)
    call(EMIT,(kind,size,first%101+100,a[5],1,second%101+80,1,1,0,m[p+12],m[p+1],*point))
    put(m,p+0x2c,0);return m,calls,obs,1
class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=arguments(c));self.c=c;self.initial=dict(self.memory);self.before_f=self.f[:]
        self.counts={INT:0,FLOAT:0};self.code=TrackedCode(self.code,self)
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63 in(5,7):
            self.dispatched_word=w;v=self.f[w>>11&31];self.f[w>>6&31]=v&0x7fffffff if w&63==5 else v^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        assert t in(INT,FLOAT,EMIT),hex(t)
        if t==EMIT:
            a=tuple(map(U,self.arguments(11)));assert a[4]==self.r[29]+0x54
            params=(*a[:4],1,*a[5:],*(read(self.memory,a[4]+4*j) for j in range(3)))
        else:params=()
        self.calls.append((t,params));self.observations.append(observation(self.memory,self.c));self.events.append(('CALL',t,params))
    def hook(self,t):
        effect(self.memory,self.c,len(self.calls))
        if t==EMIT:
            for j,v in enumerate((0x7fa54321,0x80000000,0xffffffff)):put(self.memory,self.r[29]+0x54+4*j,v)
            value=U(0x98760000+self.c.seed)
        else:self.counts[t]+=1;value=returned(self.c,t,self.counts[t])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==FLOAT:self.f[0]=value
        else:self.r[2]=value
    def verify(self):
        m,calls,obs,result=reference(self.initial,self.c)
        assert public_bytes(self.memory,self.c)==public_bytes(m,self.c),('Public memory',self.c)
        assert self.calls==calls and self.observations==obs,('Provider transcript',self.c,self.calls,calls)
        assert self.r[2]==result==1 and self.f[20:]==self.before_f[20:]
def corpus():
    for seed in range(512):yield Case(seed,seed&1,(seed//2)&1,(seed&1)*8,seed%len(MODES),(seed//3)%len(VERTICAL),(seed//7)%len(DAMPING))
    for d in range(len(DAMPING)):
        for v in range(len(VERTICAL)):yield Case(1000+d*10+v,0,0,0,0,v,d)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v22.o','candidate-v12-owner.o','normalized-v22.o')]
def fullstate(m):return (dict(m.memory),m.r,m.f,m.calls,m.observations,m.trace,m.events,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v24.json';assert not dest.exists();programs=streams();coverage=[set(),set(),set()];count=0
    for c in corpus():
        models=[]
        for j,ws in enumerate(programs):
            m=Machine(ws,c).run();m.verify();models.append(m);coverage[j]|=m.visits
        x,y,z=models
        assert (x.memory,x.r,x.calls,x.observations)==(y.memory,y.r,y.calls,y.observations)==(z.memory,z.r,z.calls,z.observations)
        assert fullstate(x)==fullstate(z);count+=1
    cuts=0
    for c in(Case(0,1,0,0,0,0,0),Case(77,1,1,8,3,5,1),Case(93,0,0,0,6,2,2)):
        complete=Machine(programs[0],c).run();complete.verify()
        for cut in range(complete.all_accesses+1):
            models=[];outcomes=[]
            for ws in(programs[0],programs[2]):
                m=Machine(ws,c);m.cut=cut
                try:m.run();outcomes.append('return')
                except AccessBoundary:outcomes.append('cut')
                models.append(m)
            assert outcomes[0]==outcomes[1] and fullstate(models[0])==fullstate(models[1]);cuts+=1
    rootcoverage=[len({p for p in s if ENTRY<=p<ENTRY+536}) for s in coverage]
    missing=[i for i in range(134) if ENTRY+4*i not in coverage[0]]
    assert rootcoverage==[131,131,131] and missing==[70,117,121],(rootcoverage,missing)
    result=dict(passed=True,cases=count,executions=count*3,root_words_visited=rootcoverage,retained_unreachable_original_words=missing,
        all_eleven_emitter_argument_words_and_point_bits_equal=True,complete_public_private_memory_and_saved_GP_FP_equal=True,
        full_constant_one_result_independent_of_provider_GP2=True,mode_zero_signed_zero_two_NaNs_infinities_and_threshold_edges=True,
        unused_previous_position_argument_and_copied_point_payload_bits_preserved=True,mutable_providers_public_aliases_and_escaped_point_writes=True,
        bounded_finite_arithmetic_RNE_model=True,original_normalized_access_cut_pairs=cuts,raw_precise_fault_prefix_equivalence_claimed=False,
        providers_are_explicit_contracts_not_transitive_gameplay=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
