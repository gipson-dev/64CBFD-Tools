"""Independent byte/call model and complete original/raw/padded MIPS executions."""
from tools.tests.game_directional_callback_emitter_150e68b0_match_inventory import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math

ACTOR,OUTPUT=0x30000,0x70000
TABLE,GATE,MODE=0x800A1190,0x800C35EA,0x800C35E8
CONSTANTS=(0x800A12F8,0x800A12FC,0x800A1300)
TARGETS=(0x150E6FAC,0x150E70CC);ORIGINS=(0x150E6E34,0x150E6ED8,0x150E6F18);BASES=(0x150E70EC,0x150E71E4)
FRNG,FACTORY,COPY=0x150ADA68,0x151491F4,0x10022EC0
COUNTS={FRNG:0,FACTORY:8,COPY:3,**{n:2 for n in TARGETS},**{n:1 for n in ORIGINS},**{n:4 for n in BASES}}
U=lambda x:x&0xFFFFFFFF
F=lambda x:floating(bits(x))
SPECIAL=(0,0x80000000,1,0x80000001,0x7FFFFF,0x800000,0x3F800000,0xBF800000,0x7F7FFFFF,0xFF7FFFFF,0x7F800000,0xFF800000,0x7FC12345)

@dataclass(frozen=True)
class Case:
    index:int=1
    actor:int=1
    gate:int=0
    mode:int=0
    origin:int=0
    target:int=0
    basis:int=0
    threshold:int=0x3F800000
    floats:tuple=(0x3E800000,0x3F000000,0x3F400000,0x3F000000)
    target_point:tuple=(0x41200000,0x41A00000,0x41F00000)
    origin_point:tuple=(0x3F800000,0x40000000,0x40400000)
    basis_values:tuple=tuple(bits(float(i)+.25)for i in range(8))
    size0:int=120
    size1:int=60
    kind:int=1
    mutation:int=0
    outcome:int=1
    phase:int=0
    seed:int=0

def corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=Case(seed=n,phase=(n%2)*8,**kw);n+=1;return c
    yield row()
    yield row(actor=0)
    for v in range(256):yield row(gate=v,mode=9,mutation=v)
    for v in range(256):yield row(mode=v,gate=1,mutation=v)
    for v in range(256):yield row(index=0xABCD0000|v,threshold=0 if v>=4 else 0x3F800000,mutation=v if v<4 else 0)
    for o,t,b in itertools.product((-1,0,1,2),(-1,0,1),(-1,0,1)):
        yield row(origin=o,target=t,basis=b,mutation=n%256,outcome=n%2)
    for field in range(4):
        for v in SPECIAL:
            values=list(Case().floats);values[field]=v;yield row(floats=tuple(values),mutation=n%256)
    for v in SPECIAL:yield row(threshold=v)
    for name in('origin_point','target_point'):
        for axis,v in itertools.product(range(3),SPECIAL):
            values=list(getattr(Case(),name));values[axis]=v;yield row(**{name:tuple(values)},mutation=n%256)
    for v in(0,1,0x7FFF,0x8000,0xFFFF):yield row(size0=v,size1=0xFFFF-v,kind=v&255)
    for mutation in range(256):
        yield row(mutation=mutation,index=mutation%4,origin=mutation%3,target=mutation%2,basis=(mutation//2)%2,outcome=mutation%2,size0=(mutation*8191)&65535,size1=(mutation*32771)&65535,kind=mutation)
    for y in SPECIAL:
        yield row(target_point=(0,y,0),origin_point=(0,0,0))
    yield row(target_point=(0x80000000,0,0),origin_point=(0,0,0x80000000))

def vector(m,p,n=3):return tuple(read(m,p+4*i)for i in range(n))
def write_vector(m,p,v):
    for i,x in enumerate(v):put(m,p+4*i,x)
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for base,size in((ACTOR-32,900),(OUTPUT-32,192)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(size)})
    m[GATE]=c.gate;m[MODE]=c.mode
    for base,values in((0x80088A20,ORIGINS),(0x80088A2C,TARGETS),(0x80088A34,BASES)):
        for i,v in enumerate(values):put(m,base+4*i,v)
    d=TABLE+(c.index&255)*16
    for i in range(16):m[d+i]=0
    put(m,d,c.threshold);m[d+4]=c.origin&255;m[d+5]=c.target&255;m[d+6]=c.basis&255;put(m,d+8,c.size0,2);put(m,d+10,c.size1,2);m[d+12]=c.kind
    for address,v in zip(CONSTANTS,(0x3E19999A,0x3E4CCCCD,0x3DCCCCCD)):put(m,address,v)
    return m

def mutations(m,c,t,n,live):
    d=TABLE+(c.index&255)*16
    if c.mutation&1 and n==0:m[GATE]=1;m[MODE]=9;put(m,d,0x3F800000)
    if c.mutation&2 and t in TARGETS:m[d+4]=255
    if c.mutation&4 and t in ORIGINS:m[d+6]=255
    if c.mutation&8 and 'target'in live:
        p=live['target']+4*(n%3);put(m,p,bits(F(floating(read(m,p))+(n+1)*.25)))
    if c.mutation&16 and 'origin'in live:
        p=live['origin']+4*(n%3);put(m,p,bits(F(floating(read(m,p))-(n+1)*.5)))
    if c.mutation&32 and t in BASES:put(m,d+8,0x8001,2);put(m,d+10,0x7FFE,2);m[d+12]=239
    if c.mutation&64 and t==FACTORY and 'basis'in live:put(m,live['basis'],bits(-17.5))
    if c.mutation&128 and t==FRNG and n>0:
        put(m,CONSTANTS[0],bits(.5));put(m,CONSTANTS[1],bits(-.25));put(m,CONSTANTS[2],bits(.25))

def publish(live,t,a):
    if t in TARGETS:live['target']=a[0]
    if t in ORIGINS:live['origin']=a[0]
    if t in BASES:live.update(origin=a[0],target=a[1],direction=a[2],basis=a[3])

def observation(m,t,a,live):
    if t in BASES:return('basis',vector(m,a[0]),vector(m,a[1]),vector(m,a[2]))
    if t==COPY:return('copy',bytes(m[a[1]+i]for i in range(68)))
    # Read only previously published objects, never an unwritten point buffer.
    if t in(FACTORY,FRNG)or t in ORIGINS:
        values=[]
        for k in(('target',)if t in ORIGINS else('target','origin')):
            if k in live:values.extend(vector(m,live[k]))
        if 'basis'in live:values.extend(vector(m,live['basis'],8))
        return('live',tuple(values))
    return None

def helper_effect(m,c,t,n,a,home,live):
    if t in TARGETS:write_vector(m,a[0],c.target_point)
    elif t in ORIGINS:write_vector(m,a[0],c.origin_point)
    elif t in BASES:write_vector(m,a[3],c.basis_values)
    elif t==COPY:
        for i in range(a[2]):m[a[0]+i]=m[a[1]+i]
    mutations(m,c,t,n,live)
    for i in range(max(4,len(a))):put(m,home+4*i,0xB5000000+n*256+i)

def trunc(x):
    if not math.isfinite(x)or x< -2147483648. or x>=2147483648.:return 0x80000000
    return U(math.trunc(x))

def reference(c,initial,home=None):
    m=dict(initial);home=STACK+c.phase-168 if home is None else home;calls=[];observations=[];live={};rng=0
    def call(t,a):
        nonlocal rng
        a=tuple(map(U,a));n=len(calls);calls.append((t,a));publish(live,t,a)
        o=observation(m,t,a,live)
        if o is not None:observations.append(o)
        helper_effect(m,c,t,n,a,home,live)
        if t==FRNG:v=c.floats[rng];rng+=1;return v
        return OUTPUT if c.outcome else 0
    if not c.actor or m[GATE]==1 and m[MODE]==9:return m,calls,observations
    sample=call(FRNG,());d=TABLE+(c.index&255)*16
    if not floating(sample)<floating(read(m,d))or m[d+4]==255:return m,calls,observations
    target,origin,direction,packet=home+152,home+140,home+128,home+60
    if m[d+5]!=255:call(TARGETS[m[d+5]],(target,ACTOR))
    else:write_vector(m,target,(0,0,0))
    if m[d+4]!=255:call(ORIGINS[m[d+4]],(origin,))
    else:write_vector(m,origin,(0,0,0))
    delta=tuple(bits(F(floating(a)-floating(b)))for a,b in zip(vector(m,target),vector(m,origin)))
    write_vector(m,direction,delta)
    if floating(delta[0])==0. and floating(delta[2])==0.:return m,calls,observations
    if m[d+6]!=255:call(BASES[m[d+6]],(origin,target,direction,packet))
    else:
        for i in(0,2,4,1,3,5):put(m,packet+4*i,0)
    sample=call(FRNG,());put(m,packet+36,bits(F(F(floating(sample)*floating(read(m,CONSTANTS[0])))+floating(read(m,CONSTANTS[1])))))
    put(m,packet+40,0)
    for i,v in enumerate(vector(m,origin)):put(m,packet+44+i*4,v)
    put(m,packet+32,0)
    sample=call(FRNG,());put(m,packet+56,bits(F(F(F(floating(sample)*100.)+150.)*floating(read(m,CONSTANTS[2])))))
    put(m,packet+60,read(m,d+8,2),2);put(m,packet+62,read(m,d+10,2),2);m[packet+64]=m[d+12]
    sample=call(FRNG,());count=trunc(F(F(floating(sample)*70.)+30.));count=U(((count&65535)^32768)-32768)
    if call(FACTORY,(count,0xFFFFFFFF,15,1,11,68,255,1)):call(COPY,(OUTPUT+40,packet,68))
    return m,calls,observations

def public(m):return{a:b for a,b in m.items()if not STACK-4096<=a<STACK+4096}

class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,args=None,connected=None):
        self.rng=0;self.live={};self.observations=[]
        super().__init__(words,fixture(c)if initial is None else dict(initial),c,entry=entry,arguments=(ACTOR if c.actor else 0,0x89ABCDEF,0x13579BDF,c.index)if args is None else args,connected=connected)
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and w&63==13:self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        super().execute(w)
    def record_call(self,t):
        assert t in COUNTS,hex(t);a=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));publish(self.live,t,a)
        o=observation(self.memory,t,a,self.live)
        if o is not None:self.observations.append(o)
    def hook(self,t):
        a=self.calls[-1][1];helper_effect(self.memory,self.case,t,len(self.calls)-1,a,self.r[29],self.live)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=OUTPUT if self.case.outcome else 0
        if t==FRNG:self.f[0]=self.case.floats[self.rng];self.rng+=1
        if t==COPY:self.r[2]=a[0]

def full(m):return(m.memory,m.r,m.f,m.condition,m.hi,m.lo,m.calls,m.observations,m.events,m.trace,m.current_pc,m.delay_of)
def variants():
    original=struct.unpack('>181I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS));assert original==padded
    return original,raw,padded

def main():
    dest=O/'guest-v21.json';assert not dest.exists()and json.loads((O/'interfaces-v19.json').read_bytes())['passed'];ws=variants();seen=set();count=0
    for c in corpus():
        machines=[Machine(w,c)for w in ws];expected,calls,obs=reference(c,fixture(c))
        for i,m in enumerate(machines):
            m.run();assert m.calls==calls,(c,i,'calls',m.calls,calls);assert m.observations==obs,(c,i,'observations',m.observations,obs)
            assert public(m.memory)==public(expected),(c,i,'shared memory');assert m.f[20:]==m.saved_f
        assert full(machines[0])==full(machines[1])==full(machines[2]),(c,'complete original/raw/padded state')
        seen.update(machines[0].visits);count+=1
    cuts=0
    for c in(Case(),Case(mutation=255,phase=8),Case(target=-1,basis=-1),Case(origin=-1),Case(actor=0),Case(outcome=0)):
        good=Machine(ws[0],c).run()
        for at in range(good.all_accesses):
            states=[]
            for w in ws:
                m=Machine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Cut did not fire')
                assert m.all_accesses==at;states.append(full(m))
            assert states[0]==states[1]==states[2];cuts+=1
    reached=seen&set(range(ENTRY,ENTRY+724,4));assert len(reached)==181,len(reached)
    result=dict(passed=True,cases=count,executions=count*3,reachable_words=len(reached),all181_words_reached=True,all256_gate_and_mode_and_low_index_bytes=True,invalid_array_indices_guest_only_with_rejecting_probability=True,all256_provider_mutation_combinations=True,all_calls_arguments_and_live_objects_observed=True,complete_original_raw_padded_memory_registers_and_access_cut_states_equal_without_exclusions=True,three_stream_fired_access_cut_sets=cuts,actual_four_descriptor_bound_separate_from_guest_sparse_indices=True,guest_reserved_and_padding_bytes_retain_seeded_stack_contents=True,invalid_float_to_s16_guest_only_INT_MIN_then_low16_model=True,helper_bodies_are_explicit_typed_observers_not_deep_execution=True,hardware_FCSR_or_gameplay_acceptance_not_claimed=True,source_SHA256=sha(SELECTED),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
