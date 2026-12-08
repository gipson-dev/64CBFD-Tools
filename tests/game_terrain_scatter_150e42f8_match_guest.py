"""Original, semantic C and normalized terrain scatter with mutable provider contracts."""
from tools.experiments.game_terrain_scatter_150e42f8_match import *
from dataclasses import dataclass,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
ENTRY=0x150e42f8;RNG=0x150ada20;QUERY=0x1510f8d8;CLASSIFY=0x1510f8cc;EMIT=0x150e4550
CENTER,SENTINEL,BASE,COUNT,TABLE=(SYMBOLS[n] for n in('D_800D99F0','D_800A1060','D_800DBE3C','D_800DBE4C','D_800DBE5C'))
ARENA,TRI=0x81100000,0x81200000
U=lambda v:v&0xffffffff
def truncdiv(a,b):return (abs(a)//abs(b))*(-1 if (a<0)!=(b<0) else 1)
def remainder(a,b):return a-truncdiv(a,b)*b
class PrefixBoundary(Exception):pass
@dataclass(frozen=True)
class Case:
    seed:int=0;attempts:int=3;mutation:int=0;alias:int=0;phase:int=0;delta:int=0;extent:int=4;sentinel:int=0xc61c4000;limit:int=0
def addresses():
    return tuple(sorted({p+j for p,n in((CENTER-8,24),(SENTINEL-4,12),(BASE-8,48),(ARENA-8,160)) for j in range(n)}))
PUBLIC=addresses()
def public(m):return bytes(m[p] for p in PUBLIC)
def fixture(c):
    m={STACK+c.phase+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in PUBLIC})
    centers=(-32768,-1,0,1,32767,12345,-23456)
    put(m,CENTER,centers[c.seed%len(centers)],2);put(m,CENTER+4,centers[(c.seed+3)%len(centers)],2)
    put(m,SENTINEL,c.sentinel);put(m,BASE,TRI);put(m,COUNT,c.extent)
    put(m,TABLE,STACK+c.phase-40 if c.alias else ARENA)
    for i in range(32):put(m,ARENA+4*i,(0,1,31,32,0x80000001,0xffffffff,0x12345678)[(c.seed+i)%7])
    return m
RANDOM=(-2147483648,-2147483647,-1001,-1000,-501,-500,-499,-1,0,1,499,500,501,1000,2147483647)
HEIGHT=(-10000,-9999,0,1,-1,16777215,16777216,16777217,-2147483648,2147483647)
def answer(m,c,target,args,counts):
    counts[target]=counts.get(target,0)+1;n=counts[target];out=STACK+c.phase-40
    if target==RNG:
        value=RANDOM[(c.seed+n-1)%len(RANDOM)]
        if c.mutation&1:
            put(m,CENTER,0x1234+n,2);put(m,CENTER+4,0x9234+n,2);put(m,SENTINEL,0x3f800000+n)
    elif target==QUERY:
        assert args[1]==10000 and args[3]==out
        value=HEIGHT[(c.seed+n-1)%len(HEIGHT)]
        # Missing output writes preserve the last result, including the initial zero.
        if (c.seed+n)%7!=0:
            delta=0 if c.alias else c.delta
            tri=0 if (c.seed+n)%11==0 else U(TRI+delta)
            put(m,out,tri)
        if c.mutation&2:
            put(m,BASE,TRI+(12 if n&1 else 0));put(m,COUNT,(0,4,-1,2)[n%4])
            if not c.alias:put(m,TABLE,ARENA+(16 if n&1 else 0))
    elif target==CLASSIFY:
        value=args[0]&31
        if c.mutation&4:
            put(m,out,0xf1234567+n);put(m,BASE,TRI+24);put(m,COUNT,7)
            put(m,ARENA+4*(n%32),0xdeadbeef+n)
    else:
        assert target==EMIT
        assert args[3]==0 and args[6]==255
        value=0xdeadbeef
        if c.mutation&2:put(m,COUNT,4);put(m,BASE,TRI)
    return U(value)
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];counts={};out=STACK+c.phase-40
    def call(t,args):
        a=tuple(map(U,args));calls.append((t,a));obs.append(public(m))
        if c.limit and len(calls)==c.limit:raise PrefixBoundary
        return answer(m,c,t,a,counts)
    x0=signed(read(m,CENTER,2)<<16)>>16;z0=signed(read(m,CENTER+4,2)<<16)>>16
    put(m,STACK+c.phase,c.attempts);put(m,out,0)
    try:
        if c.attempts>0:
            no_height=floating(read(m,SENTINEL));iteration=0
            while True:
                x=remainder(signed(call(RNG,())),500)+x0
                z=remainder(signed(call(RNG,())),500)+z0
                y=signed(call(QUERY,(x,10000,z,out)))
                triangle=read(m,out)
                if floating(bits(float(y)))!=no_height and triangle:
                    index=truncdiv(signed(U(triangle-read(m,BASE))),12)
                    if index>=0 and index<signed(read(m,COUNT)):
                        kind=call(CLASSIFY,(read(m,U(read(m,TABLE)+index*4)),))
                        if kind:call(EMIT,(bits(float(x)),bits(float(y)),bits(float(z)),0,kind,read(m,out),255))
                iteration+=1
                if iteration==c.attempts:break
    except PrefixBoundary:return m,calls,obs,True
    return m,calls,obs,False
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(U(c.attempts),))
        self.initial=dict(self.memory);self.calls=[];self.observations=[];self.counts={};self.code=TrackedCode(self.code,self)
        for r in(*range(1,29),30):self.r[r]=U(0x91827364+c.seed*0x10203+r*0x1020304)
        self.r[4]=U(c.attempts);self.r[0]=0;self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        assert t in(RNG,QUERY,CLASSIFY,EMIT),hex(t)
        if t==EMIT:a=(self.f[12],self.f[14],self.r[6],self.r[7],*self.arguments(7)[4:])
        else:a=self.arguments(0 if t==RNG else 4 if t==QUERY else 1)
        a=tuple(map(U,a));self.calls.append((t,a));self.observations.append(public(self.memory));self.events.append(('CALL',t,a))
    def hook(self,t):
        if self.c.limit and len(self.calls)==self.c.limit:raise PrefixBoundary
        value=answer(self.memory,self.c,t,self.calls[-1][1],self.counts)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(0xa5000000+r+self.c.seed*0x10000+len(self.calls))
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value;self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify(self,expected,prefix):
        m,calls,obs,halt=expected
        assert prefix==halt and public(self.memory)==public(m),('RAM/prefix',self.c)
        assert self.calls==calls,('Provider arguments',self.c,self.calls,calls)
        assert self.observations==obs,('Provider snapshots',self.c)
        if not prefix:
            assert self.f[20:]==self.before_f[20:]
            home=STACK+self.c.phase
            assert bytes(self.memory[home+j] for j in range(4,128))==bytes(self.initial[home+j] for j in range(4,128))
def corpus():
    for seed in range(96):yield Case(seed,(0,1,2,5)[seed%4],seed%8,0,(seed&1)*8,(-13,-12,-11,-1,0,1,11,12,23,24,47,48)[seed%12],(-1,0,1,4)[seed%4])
    for d in range(-25,61):yield Case(17,3,0,0,0,d,4)
    for seed in range(15):yield Case(seed,5,7)
    for seed in range(8):yield Case(seed,4,seed,1,8,0,1)
    for count in(-2147483648,-1,0):yield Case(1,count)
    for sentinel in(0,0x80000000,0x3f800000,0x7f800000,0xff800000,0x7fc00001,0xc61c4000):yield Case(2,4,1,0,0,0,4,sentinel)
    yield Case(29,2147483647,7,0,0,12,4,0xc61c4000,14)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v8.o','candidate-root-v20-owner.o','normalized-v23.o')]
def state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v27.json';assert not dest.exists();programs=streams();coverage=[set(),set(),set()];calls=0;cases=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c);models=[]
        for j,words in enumerate(programs):
            m=first if j==0 else Machine(words,c);prefix=False
            try:m.run()
            except PrefixBoundary:prefix=True
            m.verify(expected,prefix);coverage[j]|=m.visits;models.append(m)
        assert state(models[0])==state(models[2])
        calls+=len(expected[1]);cases+=1
    unreachable={39,43,44,45,55,59,60,61,83,87,88,89}
    for seen in coverage:
        missing={i for i in range(135) if ENTRY+i*4 not in seen}
        assert missing==unreachable,sorted(missing)
    cuts=0
    for c in(Case(3,3,7),Case(17,2,0,1,8,0,1)):
        baseline=Machine(programs[0],c).run();limit=baseline.all_accesses
        for cut in sorted({0,1,2,limit-1,limit,*[i*limit//24 for i in range(25)]}):
            models=[];outcomes=[]
            for words in(programs[0],programs[2]):
                m=Machine(words,c);m.cut=cut
                try:m.run();outcomes.append('return')
                except AccessBoundary:outcomes.append('cut')
                models.append(m)
            assert outcomes[0]==outcomes[1] and state(models[0])==state(models[1]);cuts+=1
    report=dict(passed=True,cases=cases,executions=cases*3,reachable_words_visited=[len(s) for s in coverage],
        unreachable_division_guard_words=sorted(unreachable),constant_divisors_500_and_12_cannot_be_zero_or_minus_one=True,
        provider_calls_in_reference=calls,all_public_RAM_provider_words_and_snapshots_equal=True,
        signed_rng_remainders_s16_centers_wrapped_address_difference_and_truncation=True,retained_triangle_word_and_escaped_output_table_alias=True,
        mutable_provider_globals_and_triangle_lifetime=True,saved_GP_FP_and_caller_frame=True,largest_positive_count_bounded_at_14_provider_calls=True,
        original_normalized_complete_state_and_access_cuts_equal=True,access_cut_pairs=cuts,raw_precise_fault_equivalence_claimed=False,
        providers_are_explicit_contracts_not_transitive_gameplay=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
