"""Check the slot 58 surface emitter against an independent call and memory model."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150CF140;FRNG=0x150ADA68;RNG=0x150ADA20
BOUNDS=0x1515C244;GROUND=0x1504715C;VECTOR=0x15143794;EMIT=0x151D9014
RECORD=0x30000;SOURCE=0x51000;STEP=0x800BE9A4
POOL=0x800A0840
LITERALS=(0x3D75C28F,0x3D902DE0,0xBF4978D6,0x3E926E98,0x401126EA,0x3FB8B43A)

@dataclass(frozen=True)
class Case:
    first:int=bits(2.5)
    radius:int=bits(2.25)
    height:int=bits(8.1)
    step:int=bits(1.)
    active:int=1
    identity:int=254
    expected:int=254
    surface:int=0x34560000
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
    m.update({RECORD+i:0xA5 for i in range(56)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,SOURCE);m[RECORD+44]=c.expected
    put(m,RECORD+48,c.first)
    put(m,SOURCE,c.active)
    if c.active:
        m[SOURCE+59]=c.identity
        if c.identity==c.expected:put(m,SOURCE+0x1D4,c.surface)
    for i,v in enumerate(LITERALS):put(m,POOL+4*i,v)
    put(m,STEP,c.step)
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[RECORD+i] for i in range(52)),read(m,STEP),fcsr)

def block(m,at,n=3):
    return tuple(read(m,at+4*i) for i in range(n))

def provider(m,c,t,args,ordinal,home):
    if t==FRNG:
        if c.mode&1 and ordinal==1:
            put(m,STEP,bits(.5));put(m,RECORD+48,bits(2.25))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==BOUNDS:
        assert args==(SOURCE,home-20,home-64,home-68)
        for i,x in enumerate((1.25,-2.5,7.125)):put(m,home-20+4*i,bits(x))
        put(m,home-64,c.radius);put(m,home-68,c.height)
    elif t==GROUND:
        assert args==(home-60,SOURCE)
        for i in range(9):put(m,home-60+i*4,0xC0DE0000+i)
        if c.mode&2:put(m,RECORD+48,bits(3.25))
    elif t==VECTOR:
        assert args[3]==home-(80 if ordinal%2 else 92)
        for i,x in enumerate((.125,-4.5,1.75)):put(m,args[3]+4*i,bits(x*ordinal))
    else:
        assert t==EMIT and args[0:2]==(home-80,home-92) and args[11]==home-60
        if c.mode&4 and ordinal==1:
            put(m,RECORD+48,bits(1.75));put(m,home-60,0)
        return 0x60000 if ordinal%2 else 0
    return 0

def observe(m,home,fcsr,t):
    state=snapshot(m,home,fcsr)
    if t==EMIT:return state+(block(m,home-80),block(m,home-92),block(m,home-60,9))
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
    owner=read(m,RECORD+40)
    if not read(m,owner) or m[RECORD+44]!=m[owner+59]:
        put(m,RECORD+14,65535,2)
        return m,calls,observations,fcsr
    if not read(m,owner+0x1D4):return m,calls,observations,fcsr
    p=RECORD+48
    base,span,offset,scale,speed,range_speed=LITERALS
    rate=calc(base,calc(call(FRNG),span,2),0)
    put(m,p,calc(read(m,p),calc(rate,read(m,STEP),2),0))
    call(BOUNDS,owner,home-20,home-64,home-68)
    distance=calc(calc(read(m,home-64),read(m,home-68),0),bits(.5),2)
    call(GROUND,home-60,owner)
    for iteration in range(8):
        if floating(read(m,p))<=1.:break
        heading=call(RNG)&255
        call(VECTOR,heading,call(RNG)%76-64,distance,home-80)
        for i in range(3):
            at=home-80+4*i
            put(m,at,calc(read(m,at),read(m,home-20+4*i),0))
        pitch=call(RNG)%54-56
        length=calc(calc(call(FRNG),range_speed,2),speed,0)
        call(VECTOR,heading,pitch,length,home-92)
        factor=call(FRNG)
        duration=call(RNG)%21+30
        alpha=call(RNG)%156+100
        draw=call(FRNG)
        a=calc(factor,scale,2)
        size=calc(calc(draw,bits(50.),2),bits(48.),0)
        call(EMIT,home-80,home-92,5,calc(a,offset,0),duration,alpha,size,1,bits(1.),bits(1.),0,
             home-60,1,0,m[RECORD+12],m[RECORD+1])
        put(m,p,calc(read(m,p),bits(1.),1))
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
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,BOUNDS:4,GROUND:2,FRNG:0,RNG:0,VECTOR:4,EMIT:16}[t])))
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
    for first,height,step,phase,rm in itertools.product((-1.,0.,1.,1.0000001192092896,2.5,4.25),
            (0.,-2.25,1.0000001192092896,2.125,4.5),(0.,.25,1.,2.),(0,8),range(4)):
        yield Case(first=bits(first),height=bits(height),step=bits(step),phase=phase,fcsr=rm)
    for mode,phase,rm in itertools.product((1,2,4,8,15),(0,8),range(4)):
        yield Case(mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,20,21,53,54,63,64,75,76,155,156,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,),float_draws=(bits(0.),bits(1.)))
    for phase,rm in itertools.product((0,8),range(4)):
        yield Case(active=0,phase=phase,fcsr=rm)
        yield Case(identity=0,phase=phase,fcsr=rm)
        yield Case(surface=0,phase=phase,fcsr=rm)
        yield Case(active=0x80000000,identity=0,expected=0,surface=1,phase=phase,fcsr=rm)
