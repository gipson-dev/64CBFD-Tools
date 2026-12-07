"""Independent packed-motion reference, hostile helpers and real retail sine."""
from pathlib import Path
from dataclasses import dataclass,replace
import hashlib,itertools,json,math,struct,sys
from tools.experiments.game_packed_oscillation_15115368_match import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests import test_game_trig_match as trig
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
ENTRY=0x15115368;SINE=0x15047d60;STATE=0x60000;PLAYER=0x800cc2d0;TICKS=0x800be9e4;RATE=0x800a2f90;RADIUS=0x800a2f94
U=lambda n:n&0xffffffff;S8=lambda n:((n&255)^128)-128;S16=lambda n:((n&65535)^32768)-32768
def f32(x):return floating(bits(x))
@dataclass(frozen=True)
class Case:
    lead:int=1;duration:int=3;speed:int=2;limit:int=1;phase_value:int=20;ticks:int=1;flags:int=0;mode:int=0;origin:int=0;height:int=100;positionX:int=0;positionZ:int=0;playerX:int=bits(501.0);playerZ:int=bits(0.0);mutation:int=0;real:int=0;phase:int=0;seed:int=1
def packed(c):return U(((c.lead&255)<<24)|((c.speed&255)<<16)|((c.duration&255)<<8)|(c.limit&255))
def fixture(c):
    assert not STACK-512<=STATE<STACK+256
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for a,n in((STATE,0xa0),(PLAYER,0x32),(TICKS,4),(RATE,8)):
        m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for a,w in trig.GLOBALS.items():put(m,a,w)
    for off,n,v in((0,4,bits(13.25)),(8,4,bits(-8.5)),(0x10,2,c.positionX),(0x12,2,c.height),(0x14,2,c.positionZ),(0x38,4,ENTRY),(0x3c,4,packed(c)),(0x7c,4,c.origin),(0x80,4,c.phase_value),(0x84,4,c.mode)):
        put(m,STATE+off,v,n)
    m[STATE+0x4f]=c.flags&255;put(m,TICKS,c.ticks);put(m,RATE,bits(0.628000021));put(m,RADIUS,bits(250000.0));put(m,PLAYER+0x14,c.playerX);put(m,PLAYER+0x1c,c.playerZ)
    return m
def public(m,c):return {a:b for a,b in m.items()if not STACK+c.phase-512<=a<STACK+c.phase+256}
def effect(m,c,ordinal):
    if not c.mutation:return
    if c.mutation&1:
        put(m,STATE+0x3c,0xff037f02 if ordinal==1 else 0x7fff0000);put(m,STATE+0x80,0x87654321);put(m,TICKS,U(-3 if ordinal==1 else 7))
    if c.mutation&2:
        put(m,STATE+0x7c,U(-321 if ordinal==1 else 777));put(m,STATE+0x12,-201 if ordinal==1 else 123,2)
    if c.mutation&4:m[STATE+0x4f]^=0x65;put(m,STATE+0x84,0x12345678)
def sine_result(c,arg,ordinal):return trig.reference(arg)if c.real else bits((0.25,-0.5,-0.75,0.125)[(c.seed+ordinal-1)%4])
def reference(initial,c):
    m=dict(initial);calls=[];observations=[];p=read(m,STATE+0x3c);lead=signed(p)>>24;duration=S8(p>>8)
    if m[STATE+0x4f]&4:put(m,STATE+0x80,U(read(m,STATE+0x80)+read(m,TICKS)))
    advancing=bool(m[STATE+0x4f]&4);current=signed(read(m,STATE+0x80));end=lead+duration
    if current<=lead:
        if not advancing and current:put(m,STATE+0x80,lead)
        return m,calls,observations
    if current<=end:
        if not advancing:put(m,STATE+0x80,end)
        return m,calls,observations
    if not advancing:current=signed(U(current+read(m,TICKS)));put(m,STATE+0x80,current)
    age=f32(float(signed(U(current-lead-duration))))
    if read(m,STATE+0x84)==0:
        angle=f32(age*floating(read(m,RATE)))
        def call(arg):
            n=len(calls)+1;value=sine_result(c,arg,n);calls.append((SINE,(arg,)));observations.append(public(m,c));effect(m,c,n);return floating(value)
        a=call(bits(f32(angle*2.0)));put(m,STATE,bits(f32(-3.0*a)))
        a=call(bits(f32(angle*3.0)));put(m,STATE+8,bits(f32(2.0*a)))
        if age>10.0:
            origin=signed(read(m,STATE+0x7c))
            if origin==0:origin=S16(read(m,STATE+0x12,2));put(m,STATE+0x7c,origin)
            p=read(m,STATE+0x3c);speed=S8(p>>16);height=S16(read(m,STATE+0x12,2));put(m,STATE+0x12,U(height-U(speed*read(m,TICKS))),2)
            drop=signed(U(origin-S16(read(m,STATE+0x12,2))))
            if drop>((p&255)<<4):put(m,STATE+0x84,1);m[STATE+0x4f]=(m[STATE+0x4f]&0x9e)|0x20
    else:
        dx=f32(floating(read(m,PLAYER+0x14))-S16(read(m,STATE+0x10,2)));dz=f32(floating(read(m,PLAYER+0x1c))-S16(read(m,STATE+0x14,2)))
        distance=f32(f32(dx*dx)+f32(dz*dz))
        if distance>floating(read(m,RADIUS)):
            origin=read(m,STATE+0x7c);put(m,STATE+0x7c,0);m[STATE+0x4f]=(m[STATE+0x4f]&0x9e)|1;put(m,STATE+0x84,0);put(m,STATE+0x80,0);put(m,STATE+0x12,origin,2)
    return m,calls,observations
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.ordinal=0;self.observations=[];connected={}
        if c.real:connected.update(zip(range(SINE,SINE+416,4),struct.unpack('>104I',(O/'interfaces-v7/sinf.bin').read_bytes())))
        super().__init__(words,fixture(c),c,entry=ENTRY,s={},arguments=(STATE,),connected=connected);self.saved_f=self.f[20:].copy()
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op==17 and fmt==20 and fn==32:self.f[fd]=bits(float(signed(self.f[fs])))
        elif op==17 and fmt==16 and fn==13:self.f[fd]=U(math.trunc(floating(self.f[fs])))
        elif op==17 and fmt==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        assert t==SINE,hex(t);a=(self.f[12],);self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(public(self.memory,self.c))
    def hook(self,t):
        assert t==SINE and not self.c.real;self.ordinal+=1;answer=sine_result(self.c,self.calls[-1][1][0],self.ordinal);effect(self.memory,self.c,self.ordinal)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=answer;self.hi,self.lo=0xa5000010,0xa5000011
    def verify(self):
        wanted,calls,obs=reference(fixture(self.c),self.c)
        assert public(self.memory,self.c)==public(wanted,self.c),('Public memory',self.c,[(hex(a),v,wanted.get(a))for a,v in public(self.memory,self.c).items()if wanted.get(a)!=v][:8])
        assert self.calls==calls,('Calls',self.c,self.calls,calls)
        assert self.observations==obs,('Observations',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.saved_f
        return self
def corpus():
    seed=0
    for lead,duration,flags,mode in itertools.product((-128,0,1,127),(-128,-1,0,1,127),(0,4,0xa5,0xff),(0,1)):
        for phase in sorted({0,lead-1,lead,lead+1,lead+duration,lead+duration+1,lead+duration+10,lead+duration+11}):
            seed+=1;yield Case(lead,duration,(-128,-1,0,1,7,127)[seed%6],(0,1,255)[seed%3],phase,(0,1,-1,7)[seed%4],flags,mode,(0,-500,300,0x7fffffff,0x80000000)[seed%5],(-32768,-1,0,32767)[seed%4],(0,32767,-32768)[seed%3],0,bits((-700.,499.,500.,501.,100000.)[seed%5]),bits((0.,700.)[seed%2]),seed=seed,phase=8*(seed%2))
    for flags,phase,ticks in itertools.product((0,4,255),(0x7fffffff,0x80000000,-1,0),(0x7fffffff,0x80000000,-1,1)):
        seed+=1;yield Case(flags=flags,phase_value=phase,ticks=ticks,seed=seed)
    for mode,x,z in itertools.product((1,-1,0x80000000),(bits(499.999969),bits(500.),bits(500.000031),bits(-501.),0x7fc12345),(bits(0.),bits(500.))):
        seed+=1;yield Case(mode=mode,playerX=x,playerZ=z,seed=seed)
    for mutation,flags in itertools.product(range(1,8),(0,4)):
        seed+=1;yield Case(mutation=mutation,flags=flags,seed=seed)
def real_cases():
    seed=10000
    for age,flags,speed in itertools.product((0,1,2,10,11,16,63,1000,0x7fffffff), (0,4),(-1,0,1)):
        seed+=1;yield Case(lead=0,duration=0,phase_value=age,flags=flags,speed=speed,real=1,seed=seed)
def streams():
    original=tuple(struct.unpack('>150I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v28-owner.o','func_15115368'),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v28-generated.o','func_15115368'),SYMBOLS));assert original==normal and len(raw)==149;return original,raw,normal
def main():
    assert not(O/'guest-v29.json').exists();programs=streams();seen=set();count=real=0;provider_seen=set()
    for c in itertools.chain(corpus(),real_cases()):
        ms=[Machine(w,c).run().verify()for w in programs];a,b,d=ms
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.calls,a.condition)==(d.memory,d.r,d.f,d.hi,d.lo,d.calls,d.condition)
        seen|=a.visits;provider_seen|={pc for pc in a.visits if SINE<=pc<SINE+416};count+=1;real+=c.real
        if count%400==0:print(json.dumps(dict(guest_cases_checked=count)),flush=True)
    cfg=CFG(programs[0],ENTRY);reachable={ENTRY+4*i for i in cfg.incoming_summary({SINE:dict(reads=[29,31],writes=[1,2,3,*range(4,16),24,25,31])})['reachable_words']};visited={pc for pc in seen if ENTRY<=pc<ENTRY+600};assert visited==reachable,('Missing target coverage',sorted(reachable-visited))
    report=dict(passed=True,cases=count,executions=count*3,real_provider_cases=real,real_provider_executions=real*3,retail_body_words=150,target_reachable_words_covered=len(visited),static_unreachable_words=[i for i in range(150)if ENTRY+4*i not in reachable],original_sine_words=104,original_sine_relevant_words_covered=len(provider_seen),original_and_normalized_complete_states_equal=True,raw_public_memory_ordered_calls_observers_and_preserved_state_equal=True,hostile_synthetic_helpers=True,integer_width_wrap_and_float_boundaries=True,hardware_FCSR_or_complete_parent_claimed=False,source_installed=False,matching_credit=0)
    (O/'guest-v29.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
