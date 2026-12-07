"""Independent actor-position model, adverse typed callbacks and the real selector leaf."""
from tools.experiments.game_linked_actor_position_150b17dc_match import O,R,B,payload,bound_blob,SYMBOLS
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x150b17dc;SELECTOR=0x1505eeb0;UPDATE=0x15056b08;SINE=0x150ad78c;GRAVITY=0x1505a770;VECTOR=0x1505a184;ANGLE=0x1505a630
ACTORS=0x800cc2d0;OWNER=0x30000;STEP=0x800be9a0;BIAS=0x800c3e78;POOL=0x8009f8c4
CONSTANTS=struct.unpack('>2I',(O/'interfaces-v3/two-position-constants.bin').read_bytes())
U=lambda v:v&0xffffffff
def f32(v):return floating(bits(v))
def add(a,b):return f32(a+b)
def sub(a,b):return f32(a-b)
def mul(a,b):return f32(a*b)
def half(v):return((v&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    mode:int=0;tick:int=0;counter:int=0;step:int=1;bias:int=0;hit:int=1;realm:int=0;mutation:int=0
    sine:int=0x3f000000;angle:int=0x1234;phase:int=0;seed:int=1;real_selector:int=0;geometry:int=0
def linked(c):return ACTORS+812*c.hit
def actor(c):return OWNER if c.realm==0 else linked(c)if c.realm==1 else ACTORS if c.realm==2 else ACTORS+812*((c.hit+1)%26)
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for base,n in((ACTORS,26*812),(OWNER,812),(POOL,8)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for index in range(26):
        p=ACTORS+812*index;put(m,p,U(-index-1))
        for off,value in((0x14,index+3.),(0x18,2.*index-7.),(0x1c,-index-11.),(0x20,1.),(0x24,-.5),(0xb8,1.25)):
            put(m,p+off,bits(value))
        put(m,p+0x7a,(index*2345)&65535,2)
    if c.hit<25:put(m,linked(c),10)
    p=actor(c)
    geometry=((7.,-9.,11.),(-0.,0.,-0.),(1e20,-1e20,1e20),(float('inf'),0.,-float('inf')),(float('nan'),1.,float('nan')),(floating(1),-floating(1),floating(0x80000001)))[c.geometry]
    for off,value in zip((0x14,0x18,0x1c),geometry):put(m,p+off,bits(value))
    m[p+0x1e5]=c.mode;m[p+0x7e]=c.tick;put(m,p+0x21c,c.counter,2);m[STEP]=c.step;m[BIAS]=c.bias
    for i,v in enumerate(CONSTANTS):put(m,POOL+4*i,v)
    return m
def public(m,c):return{a:b for a,b in m.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def snapshot(m,c):
    bases=sorted({ACTORS,OWNER,actor(c),linked(c)})
    return(bytes(m[p+i]for p in bases for i in range(812)),tuple(read(m,ACTORS+812*i)for i in range(26)),m[STEP],m[BIAS],read(m,POOL),read(m,POOL+4))
def vectors(c):return(bits(2.+c.seed%4),bits(-3.-c.seed%3),bits(4.+c.seed%5))
def effect(m,c,t):
    p,q=actor(c),linked(c)
    if c.mutation&1 and t==SELECTOR and not c.real_selector:
        m[p+0x1e5]=(c.mode+1)&255;m[p+0x7e]=255;put(m,p+0x21c,65535,2);m[STEP]=200
    if c.mutation&2 and t==UPDATE:
        m[p+0x1e5]=2 if c.seed&1 else 0;m[p+0x7e]=137;put(m,p+0x21c,12345,2)
        put(m,p+0x18,bits(71.));put(m,q+0x14,bits(-73.));m[STEP]=63
    if c.mutation&4 and t==SINE:
        put(m,q+0xb8,bits(-79.));put(m,p+0x18,bits(83.));m[p+0x7e]=151;m[STEP]=7
    if c.mutation&8 and t==GRAVITY:
        put(m,p+0x18,bits(-19.));put(m,q+0xb8,bits(3.25));m[BIAS]=255
    if c.mutation&16 and t==VECTOR:
        for off,value in((0x14,97.),(0x18,-101.),(0x1c,103.)):put(m,p+off,bits(value))
        put(m,q+0x7a,0xff80,2);m[STEP]=255;m[p+0x7e]=250
    if c.mutation&32 and t==ANGLE:
        put(m,p+0x14,bits(-107.));put(m,p+0x24,bits(109.));m[p+0x1e5]=113
def reference(initial,c):
    m=dict(initial);p,q=actor(c),linked(c);calls=[];obs=[]
    def call(t,args):
        calls.append((t,tuple(map(U,args))));obs.append(snapshot(m,c));effect(m,c,t)
    call(SELECTOR,(10,0x4100c));call(UPDATE,(p,))
    if m[p+0x1e5]==2:
        height=add(f32(read(m,p+0x21c,2)//5),160.)
        put(m,p+0x14,read(m,q+0x14));put(m,p+0x1c,read(m,q+0x1c));base=floating(read(m,q+0x18))
        put(m,p+0x20,0);put(m,p+0x18,bits(add(base,height)));m[p+0x7e]=0;put(m,p+0x24,read(m,POOL))
    else:
        phase=mul(f32(m[p+0x7e]),floating(read(m,POOL+4)));call(SINE,(bits(phase),));put(m,q+0xb8,bits(mul(floating(c.sine),6.)))
        call(GRAVITY,(p,));height=sub(floating(read(m,p+0x18)),170.);radius=mul(floating(read(m,q+0xb8)),-7.)
        put(m,q+0x18,bits(height));m[q+0x13c]=(m[BIAS]+100)&255
        call(VECTOR,(read(m,q+0x7a,2),bits(radius),0,0x41000,0x41004,0x41008));vx,vz,vy=vectors(c)
        x=add(floating(read(m,p+0x14)),floating(vx));old_yaw=read(m,q+0x7a,2)
        put(m,q+0x14,bits(x));put(m,q+0x1c,bits(add(floating(read(m,p+0x1c)),floating(vz))))
        put(m,q+0x7a,old_yaw+(m[STEP]<<8),2);m[p+0x7e]=(m[p+0x7e]+m[STEP])&255;m[q+0xad]=0
        for off in(0x3c,0x16c,0x170):put(m,q+off,0)
    dx=sub(floating(read(m,ACTORS+0x14)),floating(read(m,p+0x14)));dz=sub(floating(read(m,p+0x1c)),floating(read(m,ACTORS+0x1c)))
    call(ANGLE,(bits(dx),bits(dz),0));put(m,p+0x7a,c.angle,2);put(m,p+0x40,bits(mul(f32(half(c.angle+0x4000)),floating(0x3bb40000))))
    return m,calls,obs
SELECTOR_BLOB=(O/'interfaces-v3/func_1505EEB0.bin').read_bytes()
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,extra=None):
        self.c=c;self.observations=[];self.output_ptrs=None;self.index_ptr=None
        connected=dict(extra or{})
        if c.real_selector:connected.update(zip(range(SELECTOR,SELECTOR+68,4),struct.unpack('>17I',SELECTOR_BLOB)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=(actor(c),),connected=connected);self.saved_f=self.f[20:].copy()
    def record_call(self,t):
        assert t in(SELECTOR,UPDATE,SINE,GRAVITY,VECTOR,ANGLE),hex(t)
        if t==SELECTOR:
            args=self.arguments(2);self.index_ptr=args[1];assert args[0]==10 and args[1]-self.r[29]in(0x38,0x3c)
            args=(10,0x4100c)
        elif t in(UPDATE,GRAVITY):args=self.arguments(1)
        elif t==SINE:args=(self.f[12],)
        elif t==ANGLE:args=(self.f[12],self.f[14],self.r[6])
        else:
            args=self.arguments(6);self.output_ptrs=tuple(args[3:]);assert tuple(p-self.r[29]for p in self.output_ptrs)==(0x34,0x30,0x2c)
            args=(*args[:3],0x41000,0x41004,0x41008)
        self.calls.append((t,tuple(map(U,args))));self.events.append(('CALL',t,tuple(map(U,args))));self.observations.append(snapshot(self.memory,self.c))
    def hook(self,t):
        assert not(t==SELECTOR and self.c.real_selector)
        effect(self.memory,self.c,t)
        if t==SELECTOR:put(self.memory,self.index_ptr,self.c.hit)
        if t==VECTOR:
            for p,v in zip(self.output_ptrs,vectors(self.c)):put(self.memory,p,v)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        if self.c.mutation&64:
            for i in range(4):put(self.memory,STACK+self.c.phase+4*i,0xc5000000+i)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if t==SELECTOR:self.r[2]=linked(self.c)
        if t==SINE:self.f[0]=self.c.sine
        if t==ANGLE:self.r[2]=self.c.angle
    def verify(self,wanted):
        m,calls,obs=wanted;actual=public(self.memory,self.c);expected=public(m,self.c)
        assert actual==expected,('memory',self.c,[(hex(a),v,expected.get(a))for a,v in actual.items()if expected.get(a)!=v][:10])
        assert self.calls==calls,('calls',self.c,self.calls,calls);assert self.observations==obs,('snapshots',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.saved_f
        return self
def corpus():
    for v in range(256):yield Case(mode=v,tick=v*29&255,counter=v*257,step=v*37&255,bias=v,hit=v%26,realm=v%4,phase=8*(v%2),seed=v)
    for v in range(256):yield Case(tick=v,step=255-v,hit=v%26,realm=v%4,seed=v+300)
    for q,r in itertools.product((0,1,2,7,255,4095,13106,13107),range(5)):
        n=5*q+r
        if n<=65535:yield Case(mode=2,counter=n,hit=n%26,realm=n%4,seed=n)
    for angle,mode,realm in itertools.product((0,1,0x3fff,0x4000,0x7fff,0x8000,0xbfff,0xc000,0xffff,0xffff1234),(0,2),range(4)):
        yield Case(mode=mode,angle=angle,counter=65535,tick=255,step=255,hit=realm,realm=realm,seed=angle&65535)
    for mutation,mode,realm in itertools.product(range(128),(0,2),range(4)):
        yield Case(mode=mode,tick=255,counter=65535,step=255,bias=255,mutation=mutation,hit=(mutation+realm)%26,realm=realm,phase=8*(mutation%2),seed=mutation+1001)
    for hit,realm,phase in itertools.product(range(26),range(4),(0,8)):
        yield Case(mode=2 if hit%2 else 0,tick=hit,counter=hit*251,hit=hit,realm=realm,phase=phase,real_selector=1,seed=2001+hit)
    for value,geometry,realm in itertools.product((0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345),range(6),range(4)):
        yield Case(sine=value,geometry=geometry,realm=realm,seed=3001+geometry)
def streams():
    original=tuple(struct.unpack('>129I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v11-owner.o','func_150B17DC'),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v11-generated.o','func_150B17DC'),SYMBOLS));assert normal==original
    return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
def main():
    assert not(O/'guest-v13.json').exists()and json.loads((O/'ranges-v12.json').read_bytes())['passed']
    programs=streams();seen=set();provider=set();count=0;actual=0
    for c in corpus():
        initial=fixture(c);wanted=reference(initial,c);ms=[Machine(w,c,dict(initial)).run().verify(wanted)for w in programs]
        assert state(ms[0])==state(ms[2]);seen|={p for p in ms[0].visits if ENTRY<=p<ENTRY+516};provider|={p for p in ms[0].visits if SELECTOR<=p<SELECTOR+68};count+=1;actual+=c.real_selector
        if count%300==0:print(json.dumps(dict(cases=count)),flush=True)
    expected={ENTRY+4*i for i in range(129)if i not in(38,43,44,45)};assert seen==expected,sorted(map(hex,expected-seen))
    assert len(provider)==17
    q=dict(passed=True,cases=count,executions=count*3,actual_selector_cases=actual,actual_selector_executions=actual*3,
        all_executable_target_words=len(seen),all_target_words_retained=129,actual_selector_words_visited=17,
        original_normalized_complete_states_equal=True,raw_public_memory_calls_snapshots_and_saved_state_equal=True,
        all_six_helper_interfaces_and_three_vector_outputs_checked=True,unused_selector_output_logical_cell_map=[0x38,0x3c],
        all_phase_and_mode_bytes_and_wraparound_covered=True,actor_linked_player_aliases_checked=True,
        adverse_callback_updates_and_outgoing_and_incoming_homes_poisoned=True,hardware_FCSR_or_NaN_payload_acceptance_claimed=False,
        source_installed=False,matching_credit=0)
    (O/'guest-v13.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
