"""Independent proximity model, hostile typed helpers and actual distance code."""
from tools.experiments.game_swimming_proximity_150b10f0_match import O,R,B,payload,bound_blob,SYMBOLS
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
ENTRY=0x150b10f0;DISTANCE=0x1505a6f8;ANGLE=0x1505a630;VECTOR=0x1505a184;FINAL=0x1505e650
ACTORS=0x800cc2d0;OWNER=0x30000;TIME=0x800d1550;POOL=0x8009f8a0
CONSTANTS=struct.unpack('>7I',(O/'interfaces-v3/seven-proximity-constants.bin').read_bytes())
U=lambda v:v&0xffffffff
def f32(v):return floating(bits(v))
def add(a,b):return f32(a+b)
def sub(a,b):return f32(a-b)
def mul(a,b):return f32(a*b)
def half(v):return((v&65535)^32768)-32768

@dataclass(frozen=True)
class Case:
    first:int=0;second:int=0;height:int=0;water:int=1;yaw:int=0;angle:int=0
    scale:int=0x3f800000;mutation:int=0;phase:int=0;seed:int=1;real:int=0;alias:int=0
    geometry:int=0

def actor(c):return ACTORS if c.alias==1 else ACTORS+812 if c.alias==2 else OWNER
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for base,n in((ACTORS,2*812),(OWNER,812),(TIME,4),(POOL,28)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for i,v in enumerate(CONSTANTS):put(m,POOL+4*i,v)
    for at in(OWNER,ACTORS,ACTORS+812):
        put(m,at+0x14,bits(0.));put(m,at+0x18,bits(0.));put(m,at+0x1c,bits(0.));put(m,at+0x7a,0,2)
    x,z=((3.,4.),(0.,0.),(600.,0.),(1200.,0.),(-300.,400.),(math.inf,0.),(math.nan,0.))[c.geometry]
    p=actor(c);put(m,p+0x14,bits(x));put(m,p+0x1c,bits(z));put(m,p+0x18,c.height);put(m,p+0x7a,c.yaw,2)
    m[ACTORS+0xad]=c.water;put(m,TIME,c.scale)
    return m
def public(m,c):return{a:b for a,b in m.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def snapshot(m,c):return(bytes(m[a+i]for a in(OWNER,ACTORS,ACTORS+812)for i in range(812)),read(m,TIME),tuple(read(m,POOL+4*i)for i in range(7)))

def effect(m,c,t,ordinal):
    p=actor(c)
    if c.mutation&1 and t==DISTANCE and ordinal==1:
        put(m,p+0x18,bits(-32.));put(m,ACTORS+0x18,bits(7.));m[ACTORS+0xad]=1
        put(m,p+0x174,bits(17.));put(m,p+0x178,bits(-19.))
    if c.mutation&2 and t==DISTANCE and ordinal==2:
        put(m,p+0x174,bits(-27.));put(m,p+0x178,bits(29.));put(m,ACTORS+0x14,bits(31.));put(m,ACTORS+0x1c,bits(-37.))
    if c.mutation&4 and t==ANGLE:
        put(m,ACTORS+0x18,bits(43.));put(m,TIME,bits(.25))
    if c.mutation&8 and t==VECTOR:
        put(m,p+0x40,bits(-47.));put(m,p+0x174,bits(53.));put(m,ACTORS+0x18,bits(-59.))
    if c.mutation&16 and t==FINAL:m[p+0x125]=71;put(m,ACTORS+0x164,bits(73.))

def actual_distance(m,a,b):
    x=sub(floating(read(m,a+0x14)),floating(read(m,b+0x14)));z=sub(floating(read(m,a+0x1c)),floating(read(m,b+0x1c)))
    return bits(f32(math.sqrt(add(mul(x,x),mul(z,z)))))
def vector_values(c):return(bits(2.+c.seed%4),bits(-3.-c.seed%3),bits(4.+c.seed%5))

def reference(initial,c):
    m=dict(initial);p=actor(c);calls=[];obs=[];distance_count=0
    def call(t,args):
        nonlocal distance_count
        calls.append((t,tuple(map(U,args))));obs.append(snapshot(m,c))
        if t==DISTANCE:distance_count+=1
        effect(m,c,t,distance_count)
    put(m,p+0x174,read(m,p+0x14));put(m,p+0x178,read(m,p+0x1c));m[p+0x125]=100
    put(m,p+0x40,bits(mul(f32(half(read(m,p+0x7a,2)+0x4000)),floating(0x3bb40000))))
    # Connected distance is a leaf and has no hostile mutation. Scripted helpers
    # remain explicit adversarial extension cases with independently set returns.
    def distance(a,b):
        if c.real:
            calls.append((DISTANCE,(a,b)));obs.append(snapshot(m,c));return floating(actual_distance(m,a,b))
        call(DISTANCE,(a,b));return floating(c.first if distance_count==1 else c.second)
    if distance(ACTORS,p)<floating(CONSTANTS[0]):
        d=distance(p,ACTORS);h=sub(floating(read(m,p+0x18)),floating(read(m,ACTORS+0x18)))
        limit=1000. if h<0. else sub(floating(CONSTANTS[1]),mul(h,floating(CONSTANTS[2])))
        if d<limit and m[ACTORS+0xad]==1:
            x=sub(floating(read(m,p+0x174)),floating(read(m,ACTORS+0x14)));z=sub(floating(read(m,ACTORS+0x1c)),floating(read(m,p+0x178)))
            call(ANGLE,(bits(x),bits(z),0));remaining=sub(floating(CONSTANTS[3]),d)
            if remaining>floating(CONSTANTS[4]):
                drop=mul(mul(sub(remaining,820.),floating(CONSTANTS[5])),floating(read(m,TIME)))
                put(m,ACTORS+0x18,bits(sub(floating(read(m,ACTORS+0x18)),drop)))
            magnitude=add(mul(remaining,floating(CONSTANTS[6])),5.)
            call(VECTOR,((c.angle-0x3000)&65535,bits(magnitude),0,0x41000,0x41004,0x41008))
            vx,vz,vy=vector_values(c);put(m,ACTORS+0x164,vx);put(m,ACTORS+0x168,vz)
    call(FINAL,(p,0,bits(1.),0,0,0,0))
    return m,calls,obs

DISTANCE_BLOB=(O/'interfaces-v3/func_1505A6F8.bin').read_bytes()
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,extra=None):
        self.c=c;self.observations=[];self.distance_count=0;self.vector_ptrs=None
        connected=dict(extra or{})
        if c.real:connected.update(zip(range(DISTANCE,DISTANCE+len(DISTANCE_BLOB),4),struct.unpack('>13I',DISTANCE_BLOB)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=(actor(c),),connected=connected);self.saved_f=self.f[20:].copy()
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==4:
            fs,fd=w>>11&31,w>>6&31;self.f[fd]=bits(math.sqrt(floating(self.f[fs])))
        else:super().execute(w)
    def record_call(self,t):
        assert t in(DISTANCE,ANGLE,VECTOR,FINAL),hex(t)
        if t==DISTANCE:self.distance_count+=1;args=self.arguments(2)
        elif t==ANGLE:args=(self.f[12],self.f[14],self.r[6])
        elif t==VECTOR:
            args=self.arguments(6);self.vector_ptrs=tuple(args[3:]);assert len(set(self.vector_ptrs))==3
            assert all(p%4==0 and self.r[29]+0x30<=p<self.r[29]+0x58 for p in self.vector_ptrs),self.vector_ptrs
            args=(*args[:3],0x41000,0x41004,0x41008)
        else:args=self.arguments(7)
        self.calls.append((t,tuple(map(U,args))));self.events.append(('CALL',t,tuple(map(U,args))));self.observations.append(snapshot(self.memory,self.c))
    def hook(self,t):
        assert not(self.c.real and t==DISTANCE)
        effect(self.memory,self.c,t,self.distance_count)
        if t==VECTOR:
            for p,v in zip(self.vector_ptrs,vector_values(self.c)):put(self.memory,p,v)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        if self.c.mutation&32:
            for i in range(4):put(self.memory,STACK+self.c.phase+4*i,0xc5000000+i)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if t==DISTANCE:self.f[0]=self.c.first if self.distance_count==1 else self.c.second
        if t==ANGLE:self.r[2]=self.c.angle
    def verify(self,wanted):
        m,calls,obs=wanted
        assert public(self.memory,self.c)==public(m,self.c),('memory',self.c,[(hex(a),v,m.get(a))for a,v in public(self.memory,self.c).items()if m.get(a)!=v][:10])
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.observations==obs,('snapshots',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.saved_f
        return self

def corpus():
    seed=0
    first=(bits(-1.),0,bits(1.),CONSTANTS[0]-1,CONSTANTS[0],CONSTANTS[0]+1,0x7fc12345,0x7f800000)
    second=(bits(-1.),0,bits(100.),bits(480.)-1,bits(480.),bits(480.)+1,bits(1000.)-1,bits(1000.),bits(1000.)+1,0x7fc12345,0x7f800000)
    for a,b,h in itertools.product(first,second,(bits(-1.),0,bits(1.),bits(2000.),0x7fc12345)):
        seed+=1;yield Case(a,b,h,seed=seed,yaw=(0,0x3fff,0x4000,0x7fff,0x8000,0xbfff,0xc000,0xffff)[seed%8],angle=(0,0x2fff,0x3000,0x3001,0xffff,0x8000,0xffff1234)[seed%7],phase=8*(seed%2))
    for water,yaw in itertools.product((0,1,2,127,128,255),(0,0x3fff,0x4000,0x7fff,0x8000,0xbfff,0xc000,0xffff)):
        seed+=1;yield Case(0,bits(50.),0,water,yaw,0xffffffff,seed=seed,phase=8*(seed%2))
    for mutation,scale,geometry in itertools.product(range(64),(0,0x80000000,bits(.5),bits(-1.),bits(2.)),range(2)):
        seed+=1;yield Case(0,bits(10.),bits(-1.),0 if mutation&1 else 1,0xffff,0xffff1234,scale,mutation,8*(seed%2),seed,geometry=geometry)
    for geometry,water,h in itertools.product(range(7),(0,1,2),(bits(-5.),0,bits(2000.))):
        seed+=1;yield Case(height=h,water=water,real=1,geometry=geometry,seed=seed,phase=8*(seed%2))
    # Inner-limit equality and adjacent float words use the same single-precision
    # operation order as the retail height-dependent comparison.
    for h in(-1.,0.,1.,300.,1200.):
        limit=1000. if h<0 else sub(floating(CONSTANTS[1]),mul(h,floating(CONSTANTS[2])))
        for d in(bits(limit)-1,bits(limit),bits(limit)+1):
            seed+=1;yield Case(0,d,bits(h),seed=seed)
    for d in(bits(sub(floating(CONSTANTS[3]),floating(CONSTANTS[4])))-1,bits(sub(floating(CONSTANTS[3]),floating(CONSTANTS[4]))),bits(sub(floating(CONSTANTS[3]),floating(CONSTANTS[4])))+1):
        seed+=1;yield Case(0,d,seed=seed)

def streams():
    original=tuple(struct.unpack('>131I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v14-owner.o','func_150B10F0'),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v14-generated.o','func_150B10F0'),SYMBOLS));assert normal==original;return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
def main():
    assert not(O/'guest-v15.json').exists();programs=streams();seen=set();providers=set();count=0
    for c in corpus():
        wanted=reference(fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs]
        assert state(ms[0])==state(ms[2]);seen|={p for p in ms[0].visits if ENTRY<=p<ENTRY+524};providers|={p for p in ms[0].visits if DISTANCE<=p<DISTANCE+52};count+=1
        if count%300==0:print(json.dumps(dict(cases=count)),flush=True)
    cfg=CFG(programs[0],ENTRY);reachable={ENTRY+4*n[1]for n in cfg.edges if n[0]in('i','d')};assert seen==reachable,sorted(map(hex,reachable-seen))
    aliases=0
    for realm,phase,mutation,real in itertools.product((1,2),(0,8),(0,1,2,4,8,16,32,63),(0,1)):
        c=Case(first=0,second=bits(10.),height=bits(-1.),alias=realm,phase=phase,mutation=mutation,real=real,seed=9001)
        wanted=reference(fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs];assert state(ms[0])==state(ms[2]);aliases+=1
    report=dict(passed=True,cases=count,executions=count*3,all_reachable_target_words=len(seen),actual_distance_provider_words_visited=len(providers),actual_distance_provider_words=13,original_normalized_complete_states_equal=True,raw_public_memory_calls_snapshots_and_saved_state_equal=True,five_calls_including_both_reversed_distance_calls=True,all_six_vector_arguments_and_seven_final_arguments_qualified=True,arbitrary_hostile_volatile_registers_and_outgoing_homes=True,time_and_player_Y_aliases_coherent=True,guest_only_alias_cases=aliases,guest_only_alias_executions=aliases*3,hardware_FCSR_or_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'guest-v15.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
