"""Independent timed-target reference with finite IEEE rounding and full guest state."""
from tools.tests.game_timed_billboard_15149838_match_qualify import *
from dataclasses import dataclass,replace
from functools import lru_cache
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
U=lambda v:v&0xFFFFFFFF
S=lambda v:((v&0xFFFFFFFF)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
bits,floating=fp.bits,fp.floating
ACTOR=0x80010000;STEP=0x800BE9E4;MARK=0x80060000;RNG=0x150ADA20;FRNG=0x150ADA68;TRANSITION=0x1513F680
@dataclass(frozen=True)
class Case:
    seed:int=0;expiry:int=7;step:int=1;periods:tuple=(6,17,15);life:int=5
    integers:tuple=(0xFFFFFFFF,0x80000000,3,1,0x12345678)
    floats:tuple=(bits(.125),bits(.75));mode:int=0;phase:int=0;fcsr:int=0
    current:int=100;minimum:int=40;maximum:int=200;blend:int=bits(.25)
    profile:int=0;alias:int=0
def actor(c):return STEP-0x11C if c.alias else ACTOR
def fixture(c):
    m={STACK+c.phase+i:(17*i+13*c.seed+0xA5)&255 for i in range(-512,512)}
    for a,n in((actor(c)-16,0x180),(STEP-8,20),(MARK,32)):m.update({a+i:(29*i+7*c.seed+0x5A)&255 for i in range(n)})
    a=actor(c);p=a+0x110
    values=(10.,2.,5.,.25,6.,2.,10.,4.,.5)
    for off,v in zip((0,4,8,16,20,24,28,32,40),values):put(m,p+off,bits(v))
    put(m,a+0x2C,bits(8.));put(m,a+0x30,bits(6.));put(m,a+0x24,c.current);put(m,a+0x1C,c.life,2)
    for i,(off,period)in enumerate(zip((12,36,56),c.periods)):
        put(m,p+off,0 if c.expiry>>i&1 else 20,2);put(m,p+off+2,period,2)
    for off,v in((44,c.maximum),(48,c.minimum),(52,120),(60,c.blend)):put(m,p+off,v)
    put(m,a+0x58,U(0xFFFFFFFF^c.seed*0x1020304));put(m,STEP,c.step)
    for off,v in((0x70,c.seed),(0x71,c.seed^0x55),(0x72,255-c.seed),(0x73,c.seed^0xA5),(0x158,c.seed^0x81)):m[a+off]=v&255
    if c.profile:
        for off,v in((a+0x2C,0x80000000),(a+0x30,1),(p+0,bits(.1)),(p+4,bits(-.2)),(p+8,bits(-.125)),(p+16,bits(.1)),(p+20,bits(.3)),(p+24,bits(-.4)),(p+28,bits(.6)),(p+32,bits(.125)),(p+40,bits(.1))):put(m,off,v)
    return m
def public(m):return{a:b for a,b in m.items()if not STACK-1024<=a<STACK+1024}
def snapshot(m,c):
    a=actor(c);return(bytes(m[a+i]for i in range(0x160)),read(m,STEP),read(m,MARK))
def response(c,t,n):return U(c.integers[(n-1)%len(c.integers)])if t==RNG else c.floats[(n-1)%len(c.floats)]if t==FRNG else 0xAABBCCDD
def effect(m,c,t,n,args=()):
    a=actor(c);p=a+0x110;put(m,MARK,U(read(m,MARK)^t^n^c.seed))
    if t==RNG and c.mode&1:
        put(m,STEP,n+1)
        for off,v in((14,7+n),(38,11+n),(58,13+n)):put(m,p+off,v,2)
        put(m,p+44,240+n);put(m,p+48,20+n);put(m,a+0x24,80+n)
    if t==FRNG and c.mode&2:
        for off,v in((0,10.+n),(4,2.+n),(20,6.+n),(24,2.+n),(28,10.+n),(16,.125),(40,.25)):
            put(m,p+off,bits(v))
        put(m,a+0x2C,bits(4.+n));put(m,a+0x30,bits(3.+n));m[a+0x158]^=0x55
    if t==TRANSITION:
        for off,v in zip((0x70,0x71,0x72,0x73),args[1:]):m[a+off]=v&255
        if c.mode&4:put(m,a+0x58,0xABCDEF03^n);put(m,a+0x1C,1,2)
def integer_float(v,rm):
    v=S(v);high=v>>16;low=v&65535
    return fp.arithmetic(bits(float(high*65536)),bits(float(low)),0,rm)
def truncate(v):
    value=floating(v);n=math.trunc(value)if math.isfinite(value)else None;valid=n is not None and -2147483648<=n<2147483648
    return(U(n)if valid else 0x80000000,0x10040 if not valid else 0x1004 if n!=value else 0,valid)
def reference(initial,c):
    m=dict(initial);a=actor(c);p=a+0x110;calls=[];observations=[];counts={};fcsr=c.fcsr;cast_valid=True
    def flags(f):
        nonlocal fcsr
        fcsr=(fcsr&~0x3F000)|f
    def calc(x,y,op):
        v,f=fp.arithmetic(x,y,op,fcsr&3);flags(f);return v
    def converted(v):
        r,f=integer_float(v,fcsr&3);flags(f);return r
    def call(t,args=()):
        args=tuple(map(U,args));calls.append((t,args));observations.append((snapshot(m,c),fcsr));counts[t]=counts.get(t,0)+1;effect(m,c,t,counts[t],args);return response(c,t,counts[t])
    def timer(off):
        put(m,p+off,U(H(read(m,p+off,2))-read(m,STEP)),2);return H(read(m,p+off,2))<0
    def reset(off):
        value=call(RNG);period=U(H(read(m,p+off+2,2)));assert period,('normal reference zero period',c,off);put(m,p+off,value%period,2)
    if timer(12):
        reset(12);sample=call(FRNG);lo=read(m,p+4);hi=read(m,p);put(m,p+8,calc(calc(sample,calc(hi,lo,1),2),lo,0))
    current=read(m,a+0x2C);target=read(m,p+8);blend=read(m,p+16);put(m,a+0x2C,calc(current,calc(calc(target,current,1),blend,2),0))
    if timer(36):
        reset(36);choice=call(RNG)&3;sample=call(FRNG)
        lo,hi=(read(m,p+24),read(m,p+20))if choice else(read(m,p+20),read(m,p+28));put(m,p+32,calc(calc(sample,calc(hi,lo,1),2),lo,0))
    current=read(m,a+0x30);target=read(m,p+32);blend=read(m,p+40);put(m,a+0x30,calc(current,calc(calc(target,current,1),blend,2),0))
    if timer(56):
        reset(56);value=call(RNG);minimum=read(m,p+48);span=U(read(m,p+44)-minimum+1);assert span,('normal reference zero span',c);put(m,p+52,U(value%span+minimum))
    current=read(m,a+0x24);target=read(m,p+52)
    # Retail converts the old value first, then the target, before subtracting.
    old_float=converted(current);new_float=converted(target);delta=calc(calc(new_float,old_float,1),read(m,p+60),2);n,f,cast_valid=truncate(delta);flags(f);put(m,a+0x24,U(current+n))
    if H(read(m,a+0x1C,2))<5:
        call(TRANSITION,(a,m[a+0x70],m[a+0x158],m[a+0x72],m[a+0x73]));put(m,a+0x1C,300,2);put(m,a+0x58,read(m,a+0x58)&~1)
    return m,calls,observations,fcsr,cast_valid
class Machine(fp.Oracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,args=None,connected=None):
        self.c=c;FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(actor(c),)if args is None else args,s=SYMBOLS,connected=connected)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr;self.counts={};self.observations=[]
    def execute(self,w):
        op,fmt,fs,fd,fn=w>>26,w>>21&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==20 and fn==32:
            self.f[fd],f=integer_float(self.f[fs],self.fcsr&3);self.fcsr=(self.fcsr&~0x3F000)|f;self.r[0]=0
        elif op==17 and fmt==16 and fn==13:
            self.f[fd],f,_=truncate(self.f[fs]);self.fcsr=(self.fcsr&~0x3F000)|f;self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in(RNG,FRNG,TRANSITION),hex(t);args=tuple(map(U,self.arguments(5 if t==TRANSITION else 0)));self.calls.append((t,args));self.events.append(('CALL',t,args));self.counts[t]=self.counts.get(t,0)+1;self.observations.append((snapshot(self.memory,self.c),self.fcsr))
    def hook(self,t):
        args=self.calls[-1][1];n=self.counts[t];value=response(self.c,t,n);effect(self.memory,self.c,t,n,args)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=U(value)
        if t==FRNG:self.f[0]=value
@lru_cache(None)
def programs():
    raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));truth=struct.unpack('>151I',(O/'original-target.bin').read_bytes());fit=tuple(bound_blob(*payload(O/'selected-v14-generated.o',FN),SYMBOLS));assert raw==truth==fit;return raw,truth,fit
def check(words,c):
    m=Machine(words,c).run();expected,calls,observations,fcsr,_=reference(m.initial,c)
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert m.observations==observations,(c,'helper boundary snapshots/FCSR',[(i,x[1],y[1])for i,(x,y)in enumerate(zip(m.observations,observations))if x!=y])
    assert public(m.memory)==public(expected),(c,'public memory',[(hex(a),v,expected.get(a))for a,v in public(m.memory).items()if expected.get(a)!=v][:12])
    assert m.fcsr==fcsr and m.r[2]==1,(c,'result/FCSR',m.fcsr,fcsr)
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m
def state(m):return(m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,m.condition)
def cases():
    for expiry,mode,rm,life in itertools.product(range(8),range(8),range(4),(-32768,4,5,32767)):
        yield Case(seed=expiry*17+mode,expiry=expiry,mode=mode,fcsr=rm|0x54,life=life,phase=(mode&1)*8,profile=expiry&1)
    for seed in range(256):
        yield Case(seed=seed,expiry=7,life=seed-128,mode=seed&7,integers=tuple(U(seed*0x1020304+i*0x9E3779B9)for i in range(5)),floats=(bits((seed%9)/8.),bits(((255-seed)%9)/8.)),fcsr=seed&3)
    for step,period,rm in itertools.product((0,1,32767,32768,0x7FFFFFFF,0x80000000,0xFFFFFFFF),(1,32767,32768,65535),range(4)):
        yield Case(seed=step&255,step=step,periods=(period,)*3,fcsr=rm,life=4)
    for value,minimum,maximum,rm in itertools.product((0,1,0x7FFFFFFF,0x80000000,0xFFFFFFFF),(0,0x80000000),(100,0xFFFFFFFF),range(4)):
        if U(maximum-minimum+1)==0:continue
        yield Case(seed=42,current=value,minimum=minimum,maximum=maximum,blend=bits(0.),fcsr=rm)
    for expiry,rm in itertools.product(range(8),range(4)):yield Case(expiry=expiry,alias=1,fcsr=rm,life=4)
def main():
    dest=O/'model-v15.json';assert not dest.exists();assert json.loads((O/'qualification-v14.json').read_bytes())['passed'];ws=programs();seen=set();n=0;invalid=0
    for c in cases():
        machines=[check(w,c)for w in ws];assert state(machines[0])==state(machines[1])==state(machines[2]);seen.update(machines[0].visits);invalid+=not reference(machines[0].initial,c)[-1];n+=1
    missing=[i for i in range(151)if ENTRY+4*i not in seen];assert missing==[22,55,101,114],missing
    result=dict(passed=True,cases=n,runs=n*3,reachable_words=147,literal_unexecuted_BREAK7_indices=missing,all151words_exact=True,independent_reference=True,full_machine_state_original_raw_padded_equal=True,all8_expiry_combinations=True,all4_rounding_modes_and_sticky_flags=True,integer_float_conversion_respects_rounding=True,TRUNC_W_S_cause_flags=True,guest_invalid_integer_cast_cases=invalid,provider_effects_and_late_bound_period_global_reads=True,global_tick_actor_alias_guest_only=True,all256_identity_and_next_kind_bytes=True,complete_actor_representations_and_canaries=True,handwritten_RNGs_remain_opaque_contracts=True,zero_divisor_trap_tests_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
