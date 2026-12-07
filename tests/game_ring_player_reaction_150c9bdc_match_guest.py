"""Independent 25-player reaction model, hostile services and original handler."""
from tools.experiments.game_ring_player_reaction_150c9bdc_match import O,R,B,payload,bound_blob,SYMBOLS
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
ENTRY=0x150c9bdc;EVENT=0x1505d024;SERVICE=0x1505b9c4
ACTORS=0x800cc2d0;END=ACTORS+25*812;DESCRIPTOR=0x8009a9f8;GATE=0x800c35ea
U=lambda v:v&0xffffffff
def f32(v):return floating(bits(v))
@dataclass(frozen=True)
class Case:
    state:int=1;kind:int=1;immune:int=0;height:int=0;geometry:int=0;radius:int=0
    slot:int=0;active:int=1;mutation:int=0;real:int=0;peer:int=0;peerflag:int=0
    gate:int=0;stunned:int=0;health:int=1;previous:int=0;phase:int=0;seed:int=1;realm:int=0;origin:int=0
def owner(c):return 0x30000 if not c.realm else ACTORS+(0 if c.realm==1 else 24)*812+0x208
def coordinates(c):return((3.,4.),(0.,0.),(100.,0.),(0.,250.),(-300.,400.),(1.e10,-1.e10),(math.nan,0.),(math.inf,-math.inf),(1000.,0.))[c.geometry]
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for base,n in((ACTORS,26*812),(0x30000,84),(DESCRIPTOR,64)):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    m[GATE]=c.gate;xx,zz=coordinates(c)
    for i in range(26):
        at=ACTORS+i*812;active=i==25 or c.active==2 or c.active==1 and i==c.slot
        put(m,at,c.state if active else 0);m[at+4]=(0x53 if i%2==0 else 1)if c.active==2 else c.kind
        for off,value in((0x14,bits(xx)),(0x1c,bits(zz)),(0x28,c.height)):put(m,at+off,value)
        m[at+0x125]=c.immune;m[at+0x13c]=(c.seed+i)&1;m[at+0x124]=c.peer;m[at+0x65]=c.peerflag;m[at+0x104]=c.stunned
        m[at+0x1ca]=c.health;put(m,at+0x7a,0x8000+((c.seed+i*277)&0x7fff),2)
    for off,value in((0x10,c.origin),(0x18,0),(0x44,c.radius)):put(m,owner(c)+off,value)
    return m
def public(m,c):return{a:b for a,b in m.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def snapshot(m,c):return(bytes(m[ACTORS+i]for i in range(26*812)),bytes(m[owner(c)+i]for i in range(84)),bytes(m[DESCRIPTOR+i]for i in range(64)),m[GATE])
def effect(m,c,player):
    index=(player-ACTORS)//812
    if c.mutation&1:
        put(m,player,0xfffffffe)
        if index<24:
            at=player+812;put(m,at,1);m[at+4]=1;m[at+0x125]=0;put(m,at+0x28,0);put(m,at+0x14,read(m,owner(c)+0x10));put(m,at+0x1c,read(m,owner(c)+0x18))
    if c.mutation&2:
        put(m,owner(c)+0x10,bits(100.));put(m,owner(c)+0x18,bits(-50.));put(m,owner(c)+0x44,bits(50.))
    if c.mutation&4:m[ACTORS+c.peer*812+0x65]^=255;m[player+4]=0x53
def reference(initial,c):
    m=dict(initial);calls=[];observations=[]
    def record(t,args):calls.append((t,tuple(map(U,args))));observations.append(snapshot(m,c))
    for i in range(25):
        at=ACTORS+i*812;state=read(m,at)
        if not state or not(floating(read(m,at+0x28))<20.)or m[at+0x125]:continue
        kind=m[at+4]
        if kind!=0x53 and state!=1:continue
        x=f32(floating(read(m,at+0x14))-floating(read(m,owner(c)+0x10)));z=f32(floating(read(m,at+0x1c))-floating(read(m,owner(c)+0x18)))
        distance=f32(math.sqrt(f32(f32(x*x)+f32(z*z))));inner=f32(distance-100.)
        if kind==0x53 and not m[at+0x13c]:inner=f32(inner-150.)
        gap=f32(floating(read(m,owner(c)+0x44))-inner)
        if not(0.<=gap<250.):continue
        if kind==0x53:
            peer=m[at+0x124];m[at+0x89]=10;put(m,at+0x218,0);m[at+0x232]=19
            if m[ACTORS+peer*812+0x65]:m[at+0x232]=20
        else:
            angle=read(m,at+0x7a,2);record(EVENT,(at,0x6000e,angle,0xffffffff))
            if c.real:
                if m[GATE]==1 or m[at+0x104]or not m[at+0x1ca]:continue
                m[0x800d1340]=0;put(m,0x800d1292,angle,2);put(m,0x800d1296,angle,2)
                record(SERVICE,(END,at,DESCRIPTOR,DESCRIPTOR,14,i+1,7))
            effect(m,c,at)
    return m,calls,observations
PROVIDER=(O/'interfaces-v2/func_1505D024.bin').read_bytes()
assert len(PROVIDER)==416
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,extra=None):
        self.c=c;self.observations=[];self.current_actor=None
        connected=dict(extra or{})
        if c.real:connected.update(zip(range(EVENT,EVENT+416,4),struct.unpack('>104I',PROVIDER)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=(owner(c),c.previous),connected=connected);self.saved_f=self.f[20:].copy()
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==4:
            fs,fd=w>>11&31,w>>6&31;self.f[fd]=bits(math.sqrt(floating(self.f[fs])))
        else:super().execute(w)
    def record_call(self,t):
        assert t in(EVENT,SERVICE),hex(t);args=tuple(map(U,self.arguments(4 if t==EVENT else 7)))
        if t==EVENT:self.current_actor=args[0]
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
    def hook(self,t):
        assert t==SERVICE if self.c.real else t==EVENT
        effect(self.memory,self.c,self.current_actor)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        if self.c.mutation&8:
            for i in range(4):put(self.memory,STACK+self.c.phase+4*i,0xc5000000+i)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=0x24681357
    def verify(self,wanted):
        m,calls,obs=wanted
        assert public(self.memory,self.c)==public(m,self.c),('memory',self.c,[(hex(a),v,m.get(a))for a,v in public(self.memory,self.c).items()if m.get(a)!=v][:8])
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.observations==obs,('snapshots',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.saved_f
        return self
def corpus():
    seed=0
    for state,kind,immune,height in itertools.product((0,1,2,-1,-2147483648,2147483647),(0,1,82,83,84,255),(0,1,128,255),(bits(-20.),0,bits(20.)-1,bits(20.),bits(20.)+1,0x7fc12345,0x7f800000)):
        seed+=1;yield Case(state,kind,immune,height,slot=24 if seed&1 else 0,peer=(0,24,25)[seed%3],peerflag=seed&255,phase=8*(seed%2),seed=seed)
    for geometry,kind,seedbit in itertools.product(range(8),(1,83),(0,1)):
        for radius in(-250.,-245.,-100.,-95.,0.,5.,100.,150.,155.,250.,1000.):
            seed+=1;yield Case(kind=kind,geometry=geometry,radius=bits(radius),slot=24 if seed&1 else 0,peer=25,peerflag=seedbit,previous=(0x80000000,0x7fc12345)[seedbit],seed=seed,phase=8*(seed%2))
    for kind,flag in itertools.product((1,83),(0,1)):
        inner=-245. if kind==83 and not flag else -95.
        for boundary in(inner,inner+250.):
            at=bits(boundary)
            for word in(at-1,at,at+1):
                seed+=1;c=Case(kind=kind,radius=word,seed=seed,peerflag=flag)
                # The selected player's type-83 secondary flag is explicit.
                yield replace(c,seed=(seed&~1)|flag,phase=8*(seed%2))
    for mutation,real in itertools.product(range(16),(0,1)):
        seed+=1;yield Case(active=2,mutation=mutation,real=real,radius=0,peer=24,peerflag=1,seed=seed,phase=8*(seed%2))
    for gate,stunned,health,slot in itertools.product((0,1),(0,1),(0,1),(0,24)):
        seed+=1;yield Case(real=1,gate=gate,stunned=stunned,health=health,slot=slot,seed=seed,phase=8*(seed%2))
    yield Case(active=0,seed=8001)
    yield Case(active=0,real=1,seed=8002,phase=8)
def streams():
    original=tuple(struct.unpack('>122I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v10-owner.o','func_150C9BDC'),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v10-generated.o','func_150C9BDC'),SYMBOLS));assert normal==original;return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
def main():
    assert not(O/'guest-v12.json').exists();programs=streams();seen=set();provider=set();count=0
    for c in corpus():
        wanted=reference(fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs]
        assert state(ms[0])==state(ms[2]);seen|={p for p in ms[0].visits if ENTRY<=p<ENTRY+488};provider|={p for p in ms[0].visits if EVENT<=p<EVENT+416};count+=1
        if count%300==0:print(json.dumps(dict(cases=count)),flush=True)
    cfg=CFG(programs[0],ENTRY);reachable={ENTRY+4*n[1]for n in cfg.edges if n[0]in('i','d')};assert seen==reachable,sorted(map(hex,reachable-seen))
    aliases=0
    for realm,phase,mutation in itertools.product((1,2),(0,8),(0,8)):
        c=Case(active=2,geometry=8,origin=bits(1000.),realm=realm,phase=phase,mutation=mutation,peer=24,seed=8003);wanted=reference(fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs];assert state(ms[0])==state(ms[2]);aliases+=1
    report=dict(passed=True,cases=count,executions=count*3,all_reachable_target_words=len(seen),retained_unreachable_target_words=[i for i in range(122)if ENTRY+4*i not in reachable],actual_event_provider_words_visited=len(provider),actual_event_nested_service_arguments_and_global_writes=True,all_25_players_and_untouched_26th_sentinel=True,peer_index_domain=[0,24,25],original_normalized_complete_states_equal=True,raw_public_memory_calls_snapshots_and_saved_state_equal=True,guest_only_alias_cases=aliases,guest_only_alias_executions=aliases*3,hardware_FCSR_or_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'guest-v12.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
