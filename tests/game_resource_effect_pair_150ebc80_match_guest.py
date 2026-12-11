"""Bounded complete root execution, opaque ABI observers, independent reference."""
from tools.tests.game_resource_effect_pair_150ebc80_match_objects import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
RECORD=0x30000;GLOBAL=0x800a14fc
RNG=0x150ada20;FRNG=0x150ada68;FIRST=0x150e83ac;REQUEST=0x151d8868;SOUND=0x15164f0c;LEFT=0x151d3ff4;RIGHT=0x151d5514;BURST=0x151541b8
U=lambda n:n&0xffffffff
F=lambda n:floating(bits(n))
@dataclass(frozen=True)
class Case:
    index:int=0
    effect:int=0xa5ab00ff
    context:int=0x87654321
    x:int=17
    y:int=-91
    z:int=255
    height:int=-7
    randoms:tuple=(0xffffffff,0x80000000,55,0x7fffffff)
    floats:tuple=(0x3e800000,0x3f400000)
    parameter:int=0x3fd20c49
    mutation:int=0
    phase:int=0
    seed:int=0

def corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=Case(index=n,phase=(n%2)*8,seed=n,**kw);n+=1;return c
    yield row()
    for b in range(256):yield row(effect=0xa5ab0000|b,context=(0,1,0x80000000,0xffffffff)[b%4],mutation=b%8)
    for field in('x','y','z','height'):
        for value in(-32768,-32767,-257,-1,0,1,255,32766,32767):yield row(**{field:value},mutation=n%8)
    for field in range(4):
        for value in(0,1,20,21,55,56,100,101,0x7fffffff,0x80000000,0xfffffffe,0xffffffff):
            a=list(Case().randoms);a[field]=value;yield row(randoms=tuple(a),mutation=n%8)
    for field in('floats','parameter'):
        for value in(0,0x80000000,1,0x80000001,0x7fffff,0x800000,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345):
            yield row(**{field:(value,value^0x80000000)if field=='floats'else value},mutation=n%8)
    for m,x,y,z,h in itertools.product(range(8),(-32768,0,32767),(-17,0,19),(-1,1),(-32768,0,32767)):
        yield row(mutation=m,x=x,y=y,z=z,height=h,randoms=tuple(U(n*1664525+1013904223+i*0x80000001)for i in range(4)))

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    m.update({RECORD+i:(i*29+c.seed*11+90)&255 for i in range(-32,84)})
    for at,v in((0,c.x),(2,c.y),(4,c.z),(8,c.height)):put(m,RECORD+at,v,2)
    put(m,GLOBAL,c.parameter);return m

def vector(m,p):return tuple(read(m,p+i*4)for i in range(3))

def effects(m,c,t,n,point):
    if c.mutation&1:
        for at,v in((0,-17),(2,29),(4,-31),(8,64)):put(m,RECORD+at,v,2)
    if c.mutation&2 and point:
        axis=n%3;put(m,point+axis*4,bits(F(floating(read(m,point+axis*4))+F((n+1)*.25))))
    if c.mutation&4:put(m,GLOBAL,bits(F(n*.125-3.5)))

def reference(c,initial,before,saved_f,home=None):
    m=dict(initial);home=STACK+c.phase-152 if home is None else home;point=home+140;header=home+124;calls=[];observations=[];rng=frng=0;retained=0
    for reg,at in((16,88),(17,92),(18,96),(19,100),(20,104),(31,108)):put(m,home+at,before[reg])
    for i in range(0,12,2):put(m,home+40+4*i,(saved_f[i+1]<<32)|saved_f[i],8)
    put(m,home+156,c.effect)
    for at,v in enumerate((c.x,c.y,c.z)):put(m,point+4*at,bits(float(v)))
    half=F(c.height*.5)
    def call(t,a):
        nonlocal rng,frng,retained
        n=len(calls);calls.append((t,tuple(map(U,a))))
        if t in(FIRST,LEFT,RIGHT,BURST):retained=a[0]
        if t in(FIRST,LEFT,RIGHT,BURST):observations.append((t,vector(m,a[0])))
        elif t==REQUEST:observations.append((t,bytes(m[a[0]+i]for i in range(8))))
        effects(m,c,t,n,retained)
        for i in range(4):put(m,home+4*i,0xb5000000+i)
        if t==RNG:v=c.randoms[rng];rng+=1;return v
        if t==FRNG:v=c.floats[frng];frng+=1;return v
        return 0x50000+n*32
    duration=call(RNG,())%101+300
    call(FIRST,(point,duration,c.effect&255,c.context))
    m[header]=1;duration=call(RNG,())%21+15
    put(m,header+2,duration,2);m[header+4]=0;m[header+6]=255;m[header+5]=1
    call(REQUEST,(header,0,c.effect&255,c.context));put(m,home+16,c.context)
    call(SOUND,(0,0,0,c.effect&255,c.context));parameter=read(m,GLOBAL)
    for i in range(2):
        call(LEFT,(point,c.effect&255,c.context));call(RIGHT,(point,c.effect&255,c.context))
        sample=call(FRNG,());random=call(RNG,())%56+200
        put(m,home+16,0);put(m,home+20,c.effect&255);put(m,home+24,c.context)
        call(BURST,(point,bits(F(F(floating(sample)*4.0)+12.0)),parameter,bits(float(random)),0,c.effect&255,c.context))
        put(m,point+4,bits(F(floating(read(m,point+4))+half)))
    return m,calls,observations

class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,args=None,connected=None):
        self.rng=self.frng=0;self.retained=0
        super().__init__(words,fixture(c)if initial is None else dict(initial),c,entry=entry,arguments=(RECORD,c.effect,c.context)if args is None else args,connected=connected)
        self.observations=[]
    def record_call(self,t):
        counts={RNG:0,FRNG:0,FIRST:4,REQUEST:4,SOUND:5,LEFT:3,RIGHT:3,BURST:7};assert t in counts,hex(t)
        a=tuple(map(U,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t in(FIRST,LEFT,RIGHT,BURST):self.retained=a[0];self.observations.append((t,vector(self.memory,a[0])))
        elif t==REQUEST:self.observations.append((t,bytes(self.memory[a[0]+i]for i in range(8))))
    def hook(self,t):
        c=self.case;n=len(self.calls)-1;effects(self.memory,c,t,n,self.retained)
        for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=0x50000+n*32
        if t==RNG:self.r[2]=c.randoms[self.rng];self.rng+=1
        if t==FRNG:self.f[0]=c.floats[self.frng];self.frng+=1

def full(m):return m.memory,m.r,m.f,m.condition,m.hi,m.lo,m.events,m.calls,m.observations,m.trace,m.current_pc,m.delay_of
def variants():
    a=struct.unpack('>142I',(O/'original-target.bin').read_bytes());b=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));d=tuple(bound_blob(*payload(O/'selected-v8-generated.o',FN),SYMBOLS));assert a==d;return a,b,d

def main():
    dest=O/'guest-v14.json';assert not dest.exists() and json.loads((O/'interfaces-v10.json').read_bytes())['passed'];seen=set();count=0;ws=variants()
    for c in corpus():
        ms=[Machine(w,c)for w in ws];expected,calls,observations=reference(c,fixture(c),ms[0].before,ms[0].saved_f)
        for m in ms:
            m.run()
            assert m.memory==expected,(c,'memory',next(((hex(a),expected.get(a),m.memory.get(a))for a in set(m.memory)|set(expected)if m.memory.get(a)!=expected.get(a)),None))
            assert m.calls==calls,(c,'calls',m.calls,calls)
            assert m.observations==observations,(c,'observations',m.observations,observations)
            assert m.f[20:]==m.saved_f and m.rng==4 and m.frng==2
        assert full(ms[0])==full(ms[1])==full(ms[2]),(c,'complete final state')
        seen.update(ms[0].visits);count+=1
    cuts=0
    for c in(Case(),Case(mutation=7,phase=8,randoms=(0,0,0xffffffff,0x80000000))):
        good=Machine(ws[0],c).run()
        for at in range(good.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=Machine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Missing access cut')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    reached=seen&set(range(ENTRY,ENTRY+568,4));unreached=sorted(set(range(ENTRY,ENTRY+568,4))-reached)
    assert len(reached)==137,(len(reached),list(map(hex,unreached)))
    result=dict(passed=True,cases=count,executions=count*3,original_words_visited=len(reached),unreachable_words=list(map(hex,unreached)),all256_effect_bytes_and_full_context_bits=True,signed16_record_boundaries=True,all32bit_RNG_classes_unsigned_modulo=True,float_RNG_precedes_following_integer_draw=True,legal_record_point_and_global_mutations=True,record_and_halfheight_snapshot_before_first_provider=True,global_snapshot_after_prefix_before_loop=True,final_second_Y_update_observed=True,header_initialized_fields_and_guest_seeded_padding_observed=True,complete_memory_including152byte_frame_equal=True,all15_calls_and_observations_equal=True,complete_final_machine_states_equal=True,original_padded_fired_access_cut_pairs=cuts,raw_transient_FPR_or_fault_prefix_identity_not_claimed=True,helpers_contracted_not_deep_runtime=True,hardware_FCSR_and_enabled_COP1_exceptions_not_modeled=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
