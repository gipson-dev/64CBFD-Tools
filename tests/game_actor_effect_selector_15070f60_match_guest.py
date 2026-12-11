"""Complete selector execution with an independent byte-memory/call reference."""
from tools.tests.game_actor_effect_selector_15070f60_match_inventory import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
ACTOR,OTHER,MATRIX,MATRIX2,OUTPUT=0x30000,0x32000,0x50000,0x52000,0x70000
CURRENT,FIRST,SECOND,BIAS=0x800d154c,0x80099ba0,0x80099bac,0x80099f2c
RNG,FRNG,TRANSFORM,BURST,FACTORY,FIRST_EFFECT,SECOND_EFFECT=0x150ada20,0x150ada68,0x15143134,0x15102b38,0x151602c0,0x151d5404,0x151d5334
COUNTS={RNG:0,FRNG:0,TRANSFORM:3,BURST:14,FACTORY:11,FIRST_EFFECT:8,SECOND_EFFECT:7}
U=lambda n:n&0xffffffff
F=lambda x:floating(bits(x))
SPECIAL=(0,0x80000000,1,0x80000001,0x7fffff,0x800000,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345)


@dataclass(frozen=True)
class Case:
    index:int=0
    opcode:int=1
    flags:int=0
    matrix:int=1
    first:tuple=(0,0,0x438b0000)
    second:tuple=(0,0,0x440b0000)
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
    for choice in range(256):yield row(opcode=0xa5ab0000|choice,mutation=n%512)
    for flag in range(256):yield row(flags=flag,matrix=(flag//2)%2,opcode=n%256,mutation=n%512)
    for value in(0,1,0x100,0x10000,0x7fffff00,0x80000001,0xffffff00,0xffffffff):yield row(opcode=value,mutation=n%512)
    for field in range(4):
        for word in(0,1,4,5,155,156,200,201,0x7fffffff,0x80000000,0xfffffffe,0xffffffff):
            v=list(Case().randoms);v[field]=word;yield row(randoms=tuple(v),mutation=n%512)
    for field in range(3):
        for word in SPECIAL:
            v=list(Case().floats);v[field]=word;yield row(floats=tuple(v),mutation=n%512)
    for word in SPECIAL:yield row(bias=word,mutation=n%8)
    for name in('first','second','position'):
        for axis,word in itertools.product(range(3),SPECIAL):
            v=list(getattr(Case(),name));v[axis]=word;yield row(**{name:tuple(v)},mutation=n%512)
    positions=((1.25,-2.5,3.75),(-17.9,32767.75,-32768.5),(2147483520.,-2147483648.,0.))
    for mutation in range(512):
        pos=positions[mutation%3]
        yield row(opcode=mutation%256,mutation=mutation,position=tuple(bits(v)for v in pos),outcome=(mutation//3)%2,randoms=tuple(U(n*1664525+1013904223+i*0x80000001)for i in range(4)))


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


def effects(m,c,target,n,live):
    point,first,parameters,header,position=(live.get(k,0)for k in('point','first','parameters','header','position'))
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
    if c.mutation&64 and n==4 and first:
        for i,v in enumerate((-8.,13.,21.)):put(m,first+4*i,bits(v))
    if c.mutation&128 and n==7 and parameters:
        put(m,parameters,bits(-19.5));put(m,parameters+4,bits(27.25))
    if c.mutation&256 and target==FIRST_EFFECT and header and position:
        m[header]=7;put(m,header+2,23,2)
        for i,v in enumerate((13,-17,19)):put(m,position+4*i,U(v))


def publish(live,target,a):
    if target==TRANSFORM:live.update(first=a[0],point=a[1])
    elif target==BURST:live['parameters']=a[4]
    elif target==FACTORY:live.update(header=a[0],position=a[1])


def helper_effect(m,c,target,n,a,home,live):
    if target==TRANSFORM:
        for i,v in enumerate(c.position):put(m,a[1]+4*i,v)
    if target==FACTORY:
        for i in range(6):m[OUTPUT+i]=m[a[0]+i]
        for i in range(12):m[OUTPUT+8+i]=m[a[1]+i]
    effects(m,c,target,n,live)
    for i in range(max(4,len(a))):put(m,home+4*i,0xb5000000+n*256+i)


def observation(m,target,a,live):
    if target==TRANSFORM:return(target,vector(m,a[0]),a[2])
    if target==BURST:return(target,vector(m,a[2]),vector(m,a[3]),(read(m,a[4]),read(m,a[4]+4)),vector(m,a[8]))
    if target==FACTORY:return(target,bytes(m[a[0]+i]for i in range(6)),vector(m,a[1]),vector(m,live['point']))
    if target in(FIRST_EFFECT,SECOND_EFFECT):
        h=live['header'];meaningful=(m[h],m[h+1],read(m,h+2,2),m[h+4])
        return(target,vector(m,a[0]),meaningful,vector(m,live['position']),(read(m,live['parameters']),read(m,live['parameters']+4)),vector(m,live['first']))
    return None


def reference(c,initial,before,home=None):
    m=dict(initial);home=STACK+c.phase-152 if home is None else home;calls=[];obs=[];rng=frng=0;live={}
    put(m,home+60,before[31]);put(m,home+152,c.opcode)
    for p,values in((home+140,c.first),(home+128,c.second)):
        for i,v in enumerate(values):put(m,p+4*i,v)
    actor=read(m,CURRENT)
    if not read(m,actor+468)or m[actor+116]&15==15:return m,calls,obs
    def call(target,a):
        nonlocal rng,frng
        n=len(calls);a=tuple(map(U,a));calls.append((target,a));publish(live,target,a)
        o=observation(m,target,a,live)
        if o is not None:obs.append(o)
        helper_effect(m,c,target,n,a,home,live)
        if target==RNG:v=c.randoms[rng];rng+=1;return v
        if target==FRNG:v=c.floats[frng];frng+=1;return v
        return OUTPUT+32 if c.outcome else 0
    sample=call(FRNG,());put(m,home+120,bits(F(F(floating(sample)*180.)+150.)))
    sample=call(FRNG,());put(m,home+124,bits(F(F(floating(sample)+floating(sample))+2.5)))
    choice=1 if c.opcode&255 else 2
    call(TRANSFORM,(home+140,home+108,read(m,read(m,CURRENT)+468)+choice*64))
    put(m,home+72,choice);r0=call(RNG,());put(m,home+76,r0);r1=call(RNG,());put(m,home+84,r1);sample=call(FRNG,())
    a=(read(m,CURRENT),choice,home+140,home+128,home+120,r0%5+5,r1%156+100,bits(F(F(floating(sample)*4000.)+4000.)),home+108,255,0,0xffffffff,255,0)
    for i,v in enumerate(a[4:],4):put(m,home+4*i,v)
    call(BURST,a);m[home+100]=3;m[home+101]=255;r2=call(RNG,());put(m,home+102,r2%5+3,2);m[home+104]=0
    for i,v in enumerate(vector(m,home+108)):put(m,home+88+4*i,trunc(floating(v)))
    r3=call(RNG,());a=(home+100,home+88,r3%201+55,255,255,255,255,0,0,255,0)
    for i,v in enumerate(a[4:],4):put(m,home+4*i,v)
    call(FACTORY,a)
    for target,tail in((FIRST_EFFECT,(15,20,255,0)),(SECOND_EFFECT,(5,255,0))):
        a=(home+108,0x43fd0000,0x447d4000,0x3a8163d3,*tail)
        for i,v in enumerate(a[4:],4):put(m,home+4*i,v)
        call(target,a)
    return m,calls,obs


class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,args=None,connected=None):
        self.rng=self.frng=0;self.live={}
        super().__init__(words,fixture(c)if initial is None else dict(initial),c,entry=entry,arguments=(c.opcode,)if args is None else args,connected=connected);self.observations=[]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and(w&63)==13:self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        super().execute(w)
    def record_call(self,t):
        assert t in COUNTS,hex(t);a=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));publish(self.live,t,a)
        o=observation(self.memory,t,a,self.live)
        if o is not None:self.observations.append(o)
    def hook(self,t):
        c=self.case;n=len(self.calls)-1;a=self.calls[-1][1];helper_effect(self.memory,c,t,n,a,self.r[29],self.live)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=OUTPUT+32 if c.outcome else 0
        if t==RNG:self.r[2]=c.randoms[self.rng];self.rng+=1
        if t==FRNG:self.f[0]=c.floats[self.frng];self.frng+=1


def full(m):return m.memory,m.r,m.f,m.condition,m.hi,m.lo,m.calls,m.observations,m.events,m.trace,m.current_pc,m.delay_of


def variants():
    original=struct.unpack('>180I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v17-generic.o',FN),SYMBOLS));assert original==padded;return original,raw,padded


def main():
    dest=O/'guest-v20.json';assert not dest.exists()and json.loads((O/'interfaces-v19.json').read_bytes())['passed'];ws=variants();seen=set();count=0
    for c in corpus():
        ms=[Machine(w,c)for w in ws];expected,calls,obs=reference(c,fixture(c),ms[0].before)
        for n,m in enumerate(ms):
            m.run();assert m.memory==expected,(c,'memory',n,next(((hex(a),expected.get(a),m.memory.get(a))for a in set(expected)|set(m.memory)if expected.get(a)!=m.memory.get(a)),None))
            assert m.calls==calls and m.observations==obs,(c,'calls or observations',n,m.calls,calls,m.observations,obs);assert m.f[20:]==m.saved_f
        assert full(ms[0])==full(ms[2]);assert ms[0].r==ms[1].r and ms[0].f==ms[1].f and(ms[0].hi,ms[0].lo)==(ms[1].hi,ms[1].lo);seen.update(ms[0].visits);count+=1
    cuts=0
    for c in(Case(),Case(opcode=0,mutation=511,phase=8),Case(matrix=0),Case(flags=15)):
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
    reached=seen&set(range(ENTRY,ENTRY+720,4));assert len(reached)==180,len(reached)
    result=dict(passed=True,cases=count,executions=count*3,all180_words_reached=True,all256_selector_and_flag_bytes=True,high_argument_words_truncated_to_low_byte=True,all512_provider_mutation_combinations=True,explicit_integer_integer_float_draw_order=True,all12_calls_and_all_arguments_observed=True,integer_coordinates_snapshotted_before_last_integer_draw=True,live_first_vector_parameters_Header_Header2_and_point_mutations=True,complete_final_memory_GPR_FPR_HI_LO_equal_without_exclusions=True,original_padded_fired_access_cut_pairs=cuts,Header_pad5_guest_seeded_only_native_unspecified=True,guest_invalid_float_to_s32_INT_MIN_model=True,raw_transient_register_or_fault_prefix_identity_and_hardware_FCSR_not_claimed=True,helpers_are_explicit_typed_observers_not_deep_implementations=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
