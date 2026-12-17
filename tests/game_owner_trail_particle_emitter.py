"""Check slot 56 owner identity, surface gate, motion fallback and trail particles."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150D54C8;FRNG=0x150ADA68;RNG=0x150ADA20
LOOKUP=0x1515C0F8;AXIS=0x1514373C;CREATE=0x15130280
MOTION=0x66000;ZERO=0x800A5480
RECORD=0x30000;SOURCE=0x51000;STEP=0x800BE9A4
POOL=0x800A0A3C
LITERALS=(0x40400001,0x3C8EFA35,0x403A0C4A,0x40C00001,0x40C00001,
          0x3F10624E,0x4049FBE8,0x3F10624E,0x3E20C49C,0xC0071AA0)

@dataclass(frozen=True)
class Case:
    first:int=bits(2.5)
    step:int=bits(1.)
    live:int=1
    identity:int=241
    surface:int=14
    height:int=bits(3.)
    lookup:int=1
    float_draws:tuple=(bits(.37),bits(.125),bits(.99),bits(.75),bits(0.),bits(1.))
    integer_draws:tuple=(125,0xABCD,100,15,0xFFFFFFFF,256,0x80000001,31,101,3)
    float_flags:object=None
    mode:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0xAB
    context:int=0xCD

def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(52)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,SOURCE);m[RECORD+44]=241;put(m,RECORD+48,c.first)
    put(m,SOURCE,c.live);m[SOURCE+59]=c.identity
    put(m,SOURCE+40,c.height);put(m,SOURCE+388,c.surface)
    for offset,value in ((20,8.25),(28,-11.75),(384,5.5),(64,30.)):
        put(m,SOURCE+offset,bits(value))
    for i,x in enumerate((1.5,0.,-3.25)):
        put(m,MOTION+4*i,bits(x));put(m,ZERO+4*i,0)
    for i,v in enumerate(LITERALS):put(m,POOL+4*i,v)
    put(m,STEP,c.step)
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[RECORD+i] for i in range(52)),read(m,STEP),fcsr)

def provider(m,c,t,args,ordinal,home):
    if t==FRNG:
        if c.mode&1 and ordinal==1:
            put(m,STEP,bits(.5));put(m,RECORD+48,bits(2.25))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==LOOKUP:
        assert args==(SOURCE,home-140)
        if c.lookup:put(m,args[1],MOTION)
        return c.lookup
    if t==AXIS:
        assert args[1:]==(bits(1.),home-128,home-124)
        put(m,args[2],bits(.6));put(m,args[3],bits(-.8))
    else:
        assert t==CREATE and args[:4]==(home-120,1,0,0)
        if ordinal==1 and c.mode&2:put(m,RECORD+48,bits(3.25))
        if c.mode&4:
            put(m,SOURCE+20,bits(ordinal*7.25));put(m,MOTION,bits(ordinal*-.75))
    return 1

def observe(m,home,fcsr,t):
    state=snapshot(m,home,fcsr)
    if t==CREATE:return state+(tuple(m[home-120+i]for i in range(112)),)
    return state

def reference(initial,c,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home
    calls=[];observations=[];counts={};fcsr=c.fcsr
    def calc(a,b,op):
        nonlocal fcsr
        value,flags=fp.arithmetic(a,b,op,fcsr&3);fcsr=(fcsr&~0x3F000)|flags;return value
    def call(t,*args):
        nonlocal fcsr
        args=tuple(map(u32,args));counts[t]=counts.get(t,0)+1
        calls.append((t,args));observations.append(observe(m,home,fcsr,t))
        answer=provider(m,c,t,args,counts[t],home)
        if t==FRNG and c.float_flags is not None:fcsr=(fcsr&~0x3F000)|c.float_flags[(counts[t]-1)%len(c.float_flags)]
        return answer
    p=RECORD+48
    if not read(m,SOURCE) or m[RECORD+44]!=m[SOURCE+59]:
        put(m,RECORD+14,65535,2)
        return m,calls,observations,fcsr
    if floating(read(m,SOURCE+40))>=8. or read(m,SOURCE+388)&31!=14:
        return m,calls,observations,fcsr
    rate=calc(LITERALS[0],calc(call(FRNG),bits(1.),2),0)
    increment=calc(rate,read(m,STEP),2)
    put(m,p,calc(read(m,p),increment,0))
    if floating(read(m,p))<=1.:return m,calls,observations,fcsr
    motion=MOTION if call(LOOKUP,SOURCE,home-140) else ZERO
    angle=calc(read(m,SOURCE+64),LITERALS[1],2)
    call(AXIS,angle,bits(1.),home-128,home-124)
    x,z=read(m,home-128),read(m,home-124)
    d=home-120
    for i,v in ((0,0x200005),(4,0),(12,0),(16,0),(36,bits(1.)),(60,0),(64,0),(68,0),(92,0)):
        put(m,d+i,v)
    for i,v in ((8,0x2203),(30,5),(32,51),(34,1)):put(m,d+i,v,2)
    for i in range(20,29):m[d+i]=255
    m[d+29]=40
    for i,v in enumerate((6,8,255,255,255,0,255)):m[d+96+i]=v
    for iteration in range(16):
        side=call(RNG)&1
        along=call(FRNG);draw=call(FRNG)
        lateral=bits(35. if side else -35.)
        for i,forward,right in ((0,x,z),(8,z,x^0x80000000)):
            length=calc(forward,bits(180.),2)
            shifted=calc(read(m,SOURCE+20+i),calc(right,lateral,2),0)
            center=calc(shifted,calc(length,bits(.5),2),1)
            put(m,d+48+i,calc(center,calc(length,along,2),0))
        put(m,d+52,read(m,SOURCE+384))
        speed=calc(calc(draw,LITERALS[2],2),LITERALS[3 if side else 4],0)
        signed=speed if side else speed^0x80000000
        for i,right in ((0,z),(8,x^0x80000000)):
            drag=calc(read(m,motion+i),LITERALS[5+i//4],2)
            put(m,d+72+i,calc(calc(signed,right,2),drag,1))
            if i==0:put(m,d+76,calc(LITERALS[6],speed,2))
        put(m,d+10,call(RNG)%10+31,2)
        m[d+27]=call(RNG)%76+180
        size=calc(calc(call(FRNG),bits(364.),2),bits(111.),0)
        put(m,d+40,size);put(m,d+44,size)
        put(m,d+84,calc(calc(call(FRNG),LITERALS[8],2),LITERALS[9],0))
        put(m,d+88,0x84C207|((call(RNG)&1)<<7)|((call(RNG)&1)<<6))
        call(CREATE,d,1,0,0,m[RECORD+12],m[RECORD+1])
        put(m,p,calc(read(m,p),bits(1.),1))
        if floating(read(m,p))<=1.:break
    else:raise AssertionError('bounded emission count exceeded')
    return m,calls,observations,fcsr

class Oracle(fp.Oracle):
    def __init__(self,words,c,entry=None,connected=None,memory=None):
        if entry is None:
            entry = ENTRY
        self.c=c;self.home=STACK+c.phase
        FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(RECORD,),connected=connected)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr
        self.counts={};self.observations=[]
    def execute(self,w):
        rs,rt,rd,sh=(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31
        signed=lambda n:(u32(n)^0x80000000)-0x80000000
        if w>>26==0 and w&63==3:self.r[rd]=u32(signed(self.r[rt])>>sh)
        elif w>>26==17 and rs==16 and w&63==7:self.f[sh]=self.f[rd]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,LOOKUP:2,AXIS:4,FRNG:0,RNG:0,CREATE:6}[t])))
        if t==AXIS:args=(self.f[12],self.f[14],*args[2:])
        if t==ENTRY:self.home=self.r[29]
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.counts[t]=self.counts.get(t,0)+1
        self.observations.append(observe(self.memory,self.home,self.fcsr,t))
    def clobber(self,value):
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
    def hook(self,t):
        value=provider(self.memory,self.c,t,self.calls[-1][1],self.counts[t],self.home)
        self.clobber(value)
        if t==FRNG:
            self.f[0]=value
            if self.c.float_flags is not None:self.fcsr=(self.fcsr&~0x3F000)|self.c.float_flags[(self.counts[t]-1)%len(self.c.float_flags)]

def check(words,c):
    m=Oracle(words,c).run();expected,calls,observations,fcsr=reference(m.initial,c)
    assert m.calls==calls,(c,'calls',m.calls,calls)
    if m.observations!=observations:
        first=next((i,a,b)for i,(a,b)in enumerate(zip(m.observations,observations))if a!=b)

        raise AssertionError((c,'ordered snapshots',first))
    assert public(m.memory)==public(expected),(c,'public memory')
    assert m.fcsr==fcsr,(c,'FCSR',m.fcsr,fcsr)
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m

def cases():
    for first,lookup,step,phase,rm in itertools.product((-1.,0.,1.,1.0000001192092896,2.5),
            (0,1),(0.,.25,1.),(0,8),range(4)):
        yield Case(first=bits(first),lookup=lookup,step=bits(step),phase=phase,fcsr=rm)
    for mode,phase,rm in itertools.product((1,2,4,8,15),(0,8),range(4)):
        yield Case(mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,9,10,75,76,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,),float_draws=(bits(0.),bits(1.)))
    for live,identity,surface,height,phase in itertools.product((0,1),(1,241),(13,14,15,46,0xFFFFFFEE),(-1.,7.9999995,8.,9.),(0,8)):
        yield Case(live=live,identity=identity,surface=surface,height=bits(height),phase=phase)
