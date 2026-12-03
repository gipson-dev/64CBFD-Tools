"""N195 IEEE-single integration, aliases and all seven physical call boundaries."""
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.experiments import game_vertical_motion_1505a770_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=q.U;S=q.S;ENTRY=q.ENTRY;ACTOR=0x30000;OTHER=0x40000;TIME_STORAGE=0x60000;STEP_STORAGE=0x61000;POOL=0x62000
REGIONS=((ACTOR,812),(OTHER,812),(TIME_STORAGE,4),(STEP_STORAGE,4),(POOL,16))
@dataclass(frozen=True)
class Case:
    time:int=0x3eb33333;step:int=0x3dcccccd;velocity:int=0x3f800000;gravity:int=0x411ccccd;gate:int=0;height:int=0x42480000;time_alias:int=-1;step_alias:int=-1;seed:int=0;phase:int=0
def places(c):
    return dict(D_800D1550=TIME_STORAGE if c.time_alias<0 else ACTOR+c.time_alias,D_800994DC=STEP_STORAGE if c.step_alias<0 else ACTOR+c.step_alias,D_800994E0=POOL,D_800994E4=POOL+4,**{'.rodata':POOL})
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-256,512)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(-4,n+4)})
    for off,value in ((24,c.height),(32,c.velocity),(36,c.gravity),(40,c.gate)):put(m,ACTOR+off,value)
    put(m,TIME_STORAGE,c.time);put(m,STEP_STORAGE,c.step);s=places(c)
    put(m,s['D_800D1550'],c.time);put(m,s['D_800994DC'],c.step)
    put(m,POOL,0x3d4ccccd);put(m,POOL+4,0x3d4ccccd)
    return m
def branch(m):return floating(read(m,ACTOR+40))!=0.0 or floating(read(m,ACTOR+32))>0.0
def domain(m,c):
    if not branch(m):return True
    s=places(c);a=floating(read(m,s['D_800D1550']));b=floating(read(m,s['D_800994DC']))
    if b==0 or not math.isfinite(a) or not math.isfinite(b):return False
    v=floating(bits(a/b))
    return math.isfinite(v) and -2147483648<=v<2147483648 and math.trunc(v)<=128
mul=lambda a,b:bits(floating(a)*floating(b))
sub=lambda a,b:bits(floating(a)-floating(b))
add=lambda a,b:bits(floating(a)+floating(b))
def reference(initial,c):
    assert domain(initial,c);m=dict(initial);s=places(c);written=set();count=None
    def store(off,value):put(m,ACTOR+off,value);written.add(off)
    if branch(m):
        decrement=mul(read(m,ACTOR+36),read(m,s['D_800994DC']))
        count=math.trunc(floating(bits(floating(read(m,s['D_800D1550']))/floating(read(m,s['D_800994DC'])))))
        for _ in range(max(0,count)):
            store(32,sub(read(m,ACTOR+32),decrement))
            store(24,add(read(m,ACTOR+24),mul(read(m,ACTOR+32),0x3d4ccccd)))
    else:
        store(32,sub(read(m,ACTOR+32),mul(read(m,ACTOR+36),read(m,s['D_800D1550']))))
        store(24,add(read(m,ACTOR+24),mul(mul(read(m,ACTOR+32),read(m,s['D_800D1550'])),0x3f000000)))
    if floating(read(m,ACTOR+32))<-500.0:store(32,0xc3fa0000)
    return m,written,count
def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+512}
def nan(v):return v&0x7f800000==0x7f800000 and bool(v&0x7fffff)
def digest(m,written=()):
    h=2166136261
    for base,n in REGIONS:
        for i in range(-4,n+4):
            value=m[base+i]
            if base==ACTOR:
                off=i&~3
                if off in written and nan(read(m,base+off)):value=(0x7fc00000>>(24-8*(i%4)))&255
            h=U((h^value)*16777619)
    return h
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(ACTOR,0x81234567,0xaabbccdd,0xdeadbeef));self.c=c
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==13:
            value=floating(self.f[w>>11&31]);assert math.isfinite(value) and -2147483648<=value<2147483648
            self.f[w>>6&31]=U(math.trunc(value));return
        super().execute(w)
    def record_call(self,t):
        assert t==ENTRY;args=tuple(map(U,self.arguments(1)));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):raise AssertionError(('Unexpected leaf call',hex(t)))
def streams(c):
    s=places(c);out=[]
    for label,name in [('original','original-target.o'),('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')]:
        data,refs=q.payload(q.O/name,q.FN);out.append((label,tuple(q.bound_blob(data,refs,s))))
    assert len(out[0][1])==143 and all(words==out[0][1] for _,words in out)
    return out
def corpus():
    times=(0,0x80000000,bits(.05),bits(.1),bits(.2),bits(.3),bits(.7),bits(1.),bits(1.5),bits(2.),bits(-.1),bits(-.3))
    velocities=(0,0x80000000,bits(1.),bits(-1.),bits(500.),bits(-500.),bits(-501.),1,0x80000001,0x7f800000,0xff800000,0x7fc12345,0x7f812345)
    gravities=(0,bits(1.),bits(-1.),bits(9.8),bits(500.),0x7f800000,0xff800000,0x7fc12345)
    for i in range(256):yield Case(times[i%len(times)],(bits(.1),bits(.2),bits(1.),bits(-.1))[i%4],velocities[i%len(velocities)],gravities[i%len(gravities)],(0,0x80000000,bits(1.),0x7fc12345)[i%4],seed=i%8,phase=(i&1)*8)
    for time,velocity,gate in itertools.product(times,velocities[:8],(0,bits(1.))):yield Case(time=time,velocity=velocity,gate=gate,gravity=bits(9.8))
    for ta,sa,time,gate in itertools.product((-1,24,32,36,40),(-1,24,32,36,40),(bits(.25),bits(-.25),0,bits(.1)),(0,bits(1.))):yield Case(time=time,step=bits(.1),velocity=bits(-501.),gate=gate,time_alias=ta,step_alias=sa,seed=(ta+sa)%8)
    for n,velocity in itertools.product(range(21),(bits(1.),bits(-1000.))):yield Case(time=bits((n+.5)*.1),velocity=velocity,gate=bits(1.),gravity=bits(1.))
    for velocity,gate,gravity in itertools.product((bits(-499.),bits(-500.),bits(-501.),0x7fc12345,0x7f812345),(0,0x80000000,bits(1.)),(0,bits(100.))):yield Case(time=bits(.25),velocity=velocity,gate=gate,gravity=gravity,height=0x80000000)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def caller(words,c,row):
    rom=(q.R/'conker/conker.us.bin').read_bytes();at=int(row['call_prepared'],16);entry=int(row['call_VA'],16);window=struct.unpack_from('>2I',rom,at);end=entry+8
    connected=dict(zip(range(ENTRY,ENTRY+572,4),words));connected[end]=0
    m=Oracle(window,fixture(c),c,entry=entry,connected=connected);m.r[16]=OTHER if row['function']=='func_150B17DC' else ACTOR;m.r[17]=ACTOR;m.r[4]=ACTOR;m.f[6]=0x41280000
    before=m.r[:];sf=m.f[:];initial=dict(m.memory)
    if row['function']=='func_150B17DC':put(initial,OTHER+0xb8,0x41280000)
    expected,_,_=reference(initial,c);m.code=WindowCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Caller did not reach retail continuation')
    assert public(m.memory)==public(expected) and m.calls==[(ENTRY,(ACTOR,))]
    assert all(m.r[i]==before[i] for i in (*range(16,24),28,29,30)) and m.r[31]==end and m.f[20:]==sf[20:]
    return m
def main():
    count=0;coverage=[set() for _ in range(4)];loop_counts=set();aliases=set()
    for c in corpus():
        initial=fixture(c)
        if not domain(initial,c):continue
        expected,written,n=reference(initial,c);models=[]
        for i,(_,words) in enumerate(streams(c)):
            m=Oracle(words,initial,c);before=m.r[:];sf=m.f[:];m.run();assert public(m.memory)==public(expected),(count,c)
            assert all(m.r[j]==before[j] for j in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:]
            assert not m.calls;coverage[i]|={pc for pc in m.visits if ENTRY<=pc<ENTRY+572};models.append(m)
        assert all(full(m)==full(models[0]) for m in models[1:]);count+=1;aliases.add((c.time_alias,c.step_alias))
        if n is not None:loop_counts.add(n)
        if count%128==0:print('Guest cases',count,flush=True)
    assert [len(v) for v in coverage]==[143]*4 and set(range(21))<=loop_counts
    rows=json.loads((q.O/'original-callers.json').read_bytes());connected=0
    for c in (Case(),Case(time=bits(-.25),velocity=bits(-501.)),Case(time=0,gate=bits(1.),velocity=bits(-1000.)),Case(time_alias=32,time=bits(-.25)),Case(step_alias=24),Case(velocity=0x7fc12345)):
        for row in rows:
            models=[caller(words,c,row) for _,words in streams(c)];assert all(full(m)==full(models[0]) for m in models[1:]);connected+=4
    cuts=0
    for c in (Case(),Case(time=0,gate=bits(1.)),Case(time_alias=32,time=bits(-.25)),Case(time=bits(.45),velocity=bits(-1000.),gate=bits(1.))):
        ss=streams(c);initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
        for cut in range(base.all_accesses+1):
            models=[]
            for _,words in ss:
                m=Oracle(words,initial,c);m.cut=cut
                try:m.run()
                except AccessBoundary:assert m.all_accesses==cut
                else:assert cut==base.all_accesses
                models.append(m);cuts+=1
            assert all(full(m)==full(models[0]) for m in models[1:])
    return q.report('guest-screen',dict(function=q.FN,cases=count,executions=count*4,coverage_words=[len(v) for v in coverage],all_full_machine_states_and_access_traces_equal=True,all_public_and_guard_bytes_equal=True,all25_time_step_alias_pairs=len(aliases)==25,loop_counts=sorted(loop_counts),caller_window_executions=connected,all_seven_actor_arguments_and_real_delay_updates_observed=True,fault_prefix_executions=cuts,no_stack_frame_or_outgoing_calls=True,float_domain='Binary32 operations; finite s32-representable quotient when conversion executes, at most128 positive steps; no FCSR/trap-equivalence claim',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
