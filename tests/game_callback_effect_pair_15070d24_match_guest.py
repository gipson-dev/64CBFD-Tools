"""Complete callback behavior with an independent memory/call reference."""
from tools.tests.game_callback_effect_pair_15070d24_match_inventory import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
ACTOR,OTHER,MATRIX,MATRIX2,OUTPUT=0x30000,0x32000,0x50000,0x52000,0x70000
CURRENT,FIRST,SECOND,BIAS=0x800d154c,0x80099b88,0x80099b94,0x80099f2c
RNG,FRNG,TRANSFORM,BURST,FACTORY=0x150ada20,0x150ada68,0x15143134,0x15102b38,0x151602c0
COUNTS={RNG:0,FRNG:0,TRANSFORM:3,BURST:14,FACTORY:11}
U=lambda n:n&0xffffffff
F=lambda x:floating(bits(x))
SPECIAL=(0,0x80000000,1,0x80000001,0x7fffff,0x800000,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345)
@dataclass(frozen=True)
class Case:
    index:int=0
    opcode:int=0xa5ab004c
    flags:int=0
    matrix:int=1
    first:tuple=(0,0,0x44080000)
    second:tuple=(0,0,0x442f0000)
    randoms:tuple=(0xffffffff,0x80000000,5,0x7fffffff)
    floats:tuple=(0x3e800000,0x3f400000,0x3f000000)
    bias:int=0x455a8000
    position:tuple=(0x3fa00000,0xc0200000,0x40700000)
    mutation:int=0
    outcome:int=1
    phase:int=0
    seed:int=0

def corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=Case(index=n,phase=(n%2)*8,seed=n,**kw);n+=1;return c
    yield row()
    for flag,matrix in itertools.product(range(256),(0,1)):yield row(flags=flag,matrix=matrix,mutation=n%64)
    for value in(0,1,76,0x7fffffff,0x80000000,0xffffffff):yield row(opcode=value,mutation=n%64)
    for field in range(4):
        for word in(0,1,5,6,155,156,200,201,0x7fffffff,0x80000000,0xfffffffe,0xffffffff):
            v=list(Case().randoms);v[field]=word;yield row(randoms=tuple(v),mutation=n%64)
    for field in range(3):
        for word in SPECIAL:
            v=list(Case().floats);v[field]=word;yield row(floats=tuple(v),mutation=n%64)
    for word in SPECIAL:yield row(bias=word,mutation=n%8)
    for name in('first','second','position'):
        for axis,word in itertools.product(range(3),SPECIAL):
            v=list(getattr(Case(),name));v[axis]=word;yield row(**{name:tuple(v)},mutation=n%64)
    for mutation,pos,outcome in itertools.product(range(64),((1.25,-2.5,3.75),(-17.9,32767.75,-32768.5),(2147483520.,-2147483648.,0.)),(0,1)):
        yield row(mutation=mutation,position=tuple(bits(x)for x in pos),outcome=outcome,randoms=tuple(U(n*1664525+1013904223+i*0x80000001)for i in range(4)))

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for base,size in((ACTOR-32,876),(OTHER-32,876),(MATRIX-32,0x440),(MATRIX2-32,0x440),(OUTPUT-32,112)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(size)})
    put(m,CURRENT,ACTOR);m[ACTOR+116]=c.flags;put(m,ACTOR+468,MATRIX if c.matrix else 0);m[OTHER+116]=1;put(m,OTHER+468,MATRIX2)
    for base,values in((FIRST,c.first),(SECOND,c.second)):
        for i,v in enumerate(values):put(m,base+i*4,v)
    put(m,BIAS,c.bias);return m

def vector(m,p):return tuple(read(m,p+4*i)for i in range(3))
def trunc(x):
    if not math.isfinite(x)or x< -2147483648.0 or x>=2147483648.0:return 0x80000000
    return U(math.trunc(x))

def effects(m,c,target,n,point):
    if c.mutation&1 and n==0:put(m,CURRENT,OTHER)
    if c.mutation&2 and target==TRANSFORM:
        put(m,CURRENT,ACTOR);m[ACTOR+116]=15;put(m,ACTOR+468,0)
        for base,values in((FIRST,(1.25,-2.5,3.75)),(SECOND,(-4.25,5.5,-6.75))):
            for i,v in enumerate(values):put(m,base+4*i,bits(v))
        put(m,BIAS,bits(100.5))
    if c.mutation&4 and point:
        axis=n%3;put(m,point+axis*4,bits(F(floating(read(m,point+axis*4))+(n+1)*.25)))
    if c.mutation&8 and n==5:put(m,BIAS,bits(-37.5))
    if c.mutation&16 and target==BURST:
        for i,v in enumerate((-7.75,9.5,11.25)):put(m,point+4*i,bits(v))
    if c.mutation&32 and n==8:
        for i,v in enumerate((123.5,-321.5,222.5)):put(m,point+4*i,bits(v))

def helper_effect(m,c,target,n,args,home,point):
    if target==TRANSFORM:
        for i,v in enumerate(c.position):put(m,args[1]+4*i,v)
    if target==FACTORY:
        for i in range(6):m[OUTPUT+i]=m[args[0]+i]
        for i in range(12):m[OUTPUT+8+i]=m[args[1]+i]
    effects(m,c,target,n,point)
    for i in range(max(4,len(args))):put(m,home+4*i,0xb5000000+n*256+i)

def observation(m,target,a,point):
    if target==TRANSFORM:return(target,vector(m,a[0]),a[2])
    if target==BURST:return(target,vector(m,a[2]),vector(m,a[3]),(read(m,a[4]),read(m,a[4]+4)),vector(m,a[8]))
    if target==FACTORY:return(target,bytes(m[a[0]+i]for i in range(6)),vector(m,a[1]),vector(m,point))
    return None

def reference(c,initial,before,home=None):
    m=dict(initial);home=STACK+c.phase-144 if home is None else home;calls=[];obs=[];rng=frng=0;retained=0
    put(m,home+60,before[31]);put(m,home+144,c.opcode)
    for p,values in((home+132,c.first),(home+120,c.second)):
        for i,v in enumerate(values):put(m,p+4*i,v)
    actor=read(m,CURRENT)
    if not read(m,actor+468)or m[actor+116]&15==15:return m,calls,obs
    def call(target,a):
        nonlocal rng,frng,retained
        n=len(calls);a=tuple(map(U,a));calls.append((target,a))
        if target==TRANSFORM:retained=a[1]
        o=observation(m,target,a,retained)
        if o is not None:obs.append(o)
        helper_effect(m,c,target,n,a,home,retained)
        if target==RNG:v=c.randoms[rng];rng+=1;return v
        if target==FRNG:v=c.floats[frng];frng+=1;return v
        return OUTPUT+32 if c.outcome else 0
    sample=call(FRNG,());put(m,home+112,bits(F(F(floating(sample)*101.)+151.)))
    sample=call(FRNG,());put(m,home+116,bits(F(F(floating(sample)*4.)+4.)))
    call(TRANSFORM,(home+132,home+100,read(m,read(m,CURRENT)+468)+64))
    r0=call(RNG,());put(m,home+68,r0);r1=call(RNG,());put(m,home+72,r1);sample=call(FRNG,())
    a=(read(m,CURRENT),1,home+132,home+120,home+112,r0%6+5,r1%156+100,bits(F(F(floating(sample)*2496.)+floating(read(m,BIAS)))),home+100,255,0,0xffffffff,255,0)
    for i,v in enumerate(a[4:],4):put(m,home+4*i,v)
    call(BURST,a);m[home+92]=3;m[home+93]=255;r2=call(RNG,());put(m,home+94,r2%6+10,2);m[home+96]=0
    for i,v in enumerate(vector(m,home+100)):put(m,home+80+4*i,trunc(floating(v)))
    r3=call(RNG,());a=(home+92,home+80,r3%201+55,255,255,255,255,0,0,255,0)
    for i,v in enumerate(a[4:],4):put(m,home+4*i,v)
    call(FACTORY,a);return m,calls,obs

class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,args=None,connected=None):
        self.rng=self.frng=0;self.retained=0
        super().__init__(words,fixture(c)if initial is None else dict(initial),c,entry=entry,arguments=(c.opcode,)if args is None else args,connected=connected)
        self.observations=[]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and(w&63)==13:
            self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        super().execute(w)
    def record_call(self,t):
        assert t in COUNTS,hex(t);a=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==TRANSFORM:self.retained=a[1]
        o=observation(self.memory,t,a,self.retained)
        if o is not None:self.observations.append(o)
    def hook(self,t):
        c=self.case;n=len(self.calls)-1;a=self.calls[-1][1];helper_effect(self.memory,c,t,n,a,self.r[29],self.retained)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=OUTPUT+32 if c.outcome else 0
        if t==RNG:self.r[2]=c.randoms[self.rng];self.rng+=1
        if t==FRNG:self.f[0]=c.floats[self.frng];self.frng+=1

def full(m):return m.memory,m.r,m.f,m.condition,m.hi,m.lo,m.calls,m.observations,m.events,m.trace,m.current_pc,m.delay_of
def comparable_memory(m,home):return{a:v for a,v in m.items()if not home+68<=a<home+76}
def variants():
    original=struct.unpack('>143I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v15-generic.o',FN),SYMBOLS));assert original==padded;return original,raw,padded

def main():
    dest=O/'guest-v20.json';assert not dest.exists()and json.loads((O/'interfaces-v18.json').read_bytes())['passed']and json.loads((O/'objects-v15.json').read_bytes())['passed'];ws=variants();seen=set();count=0
    for c in corpus():
        ms=[Machine(w,c)for w in ws];expected,calls,obs=reference(c,fixture(c),ms[0].before);home=STACK+c.phase-144
        for n,m in enumerate(ms):
            m.run();memory=comparable_memory(m.memory,home)if n==1 else m.memory;want=comparable_memory(expected,home)if n==1 else expected
            assert memory==want,(c,'memory',n,next(((hex(a),want.get(a),memory.get(a))for a in set(want)|set(memory)if want.get(a)!=memory.get(a)),None))
            assert m.calls==calls and m.observations==obs,(c,'calls or observations',n,m.calls,calls,m.observations,obs)
            assert m.f[20:]==m.saved_f
        assert full(ms[0])==full(ms[2]);assert ms[0].r==ms[1].r and ms[0].f==ms[1].f;seen.update(ms[0].visits);count+=1
    cuts=0
    for c in(Case(),Case(mutation=63,phase=8),Case(matrix=0),Case(flags=15)):
        good=Machine(ws[0],c).run()
        for at in range(good.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=Machine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    reached=seen&set(range(ENTRY,ENTRY+572,4));assert len(reached)==143,len(reached)
    result=dict(passed=True,cases=count,executions=count*3,original_words_visited=len(reached),all256_flag_bytes_and_null_matrix_paths=True,full_signed32_opcode_and_unsigned_RNG_bit_classes=True,explicit_integer_integer_float_draw_order=True,legal_current_actor_vector_bias_and_live_point_mutations=True,both_global_vectors_copied_before_gates=True,integer_coordinates_snapshotted_before_last_RNG_draw=True,all10_calls_14argument_burst_and11argument_factory_observed=True,complete_original_padded_states_equal=True,raw_memory_equal_except8_unused_private_RNG_bytes=True,raw_and_original_final_GPR_FPR_equal=True,original_padded_fired_access_cut_pairs=cuts,Header_pad5_guest_seeded_only_native_unspecified=True,guest_invalid_float_to_s32_INT_MIN_model=True,hardware_FCSR_and_raw_fault_prefix_identity_not_claimed=True,helpers_are_explicit_typed_observers_not_deep_implementations=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
