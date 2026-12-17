"""Check the slot 88 edge emitter against an independent call and memory model."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150B0D20;FRNG=0x150ADA68;RNG=0x150ADA20
LOOKUP=0x1515C0F8;AXIS=0x1514373C;SAMPLE=0x150B0A60;VECTOR=0x15143794;EMIT=0x151D9014
RECORD=0x30000;SOURCE=0x51000;STEP=0x800BE9A4
POOL=0x8009F860;PLAYERS=0x800CC2D0;MOTION=0x66000;PROFILE=0x70000;ZERO=0x800A5480
LITERALS=(0x3F800000,0x3FA126EA,0,0x3F8A1CAC,0x3F360B61,0x3FACCCCD,0x3C8EFA35,
          0x407147AE,0x3FB33333,0x3F6CCCCE,0x4081EB85,0x3E3645A2,0xBEE24DD4,0x3D343959)

@dataclass(frozen=True)
class Case:
    first:int=bits(2.5)
    speed:int=bits(32.)
    reference_speed:int=bits(20.)
    step:int=bits(1.)
    active:int=1
    identity:int=254
    expected:int=254
    lookup:int=1
    player:int=3
    kind:int=2
    heading:int=0xF1B4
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
        if c.identity==c.expected:
            m[SOURCE+0x124]=c.player
            base=PLAYERS+c.player*0x32C
            put(m,base+0x31C,PROFILE);m[PROFILE+79]=c.kind
            put(m,base+68,c.reference_speed);put(m,SOURCE+60,c.speed);put(m,SOURCE+64,bits(137.25))
    for i,x in enumerate((.125,-1.75,9.5)):
        put(m,MOTION+4*i,bits(x));put(m,ZERO+4*i,0)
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
    if t==LOOKUP:
        assert args==(SOURCE,home-44)
        if not c.lookup:return 0
        put(m,home-44,MOTION)
        return 1
    if t==AXIS:
        assert args[2:]==(home-32,home-28)
        put(m,home-32,bits(.375));put(m,home-28,bits(-.75))
    elif t==SAMPLE:
        assert args==(SOURCE,PLAYERS+c.player*0x32C,home-32,home-40,home-56,home-70)
        put(m,home-70,c.heading+ordinal,2)
        for i,x in enumerate((12.125,-4.,.5)):put(m,home-56+4*i,bits(x*ordinal))
    elif t==VECTOR:
        assert args[3]==home-68
        for i,x in enumerate((.125,-4.5,1.75)):put(m,args[3]+4*i,bits(x*ordinal))
    else:
        assert t==EMIT and args[:2]==(home-56,home-68)
        if c.mode&2 and ordinal==1:put(m,RECORD+48,bits(3.25))
        if c.mode&4:put(m,MOTION+8,bits(-.75*ordinal))
        return 0x60000 if ordinal%2 else 0
    return 0

def observe(m,home,fcsr,t):
    state=snapshot(m,home,fcsr)
    if t==EMIT:return state+(block(m,home-56),block(m,home-68))
    if t==SAMPLE:return state+(block(m,home-32,2),block(m,home-40,2))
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
    player=PLAYERS+0x32C*m[owner+0x124]
    if m[read(m,player+0x31C)+79]!=2:return m,calls,observations,fcsr
    limit=calc(read(m,player+68),LITERALS[5],2)
    if max(floating(read(m,owner+60)),floating(limit))<=26.:return m,calls,observations,fcsr
    p=RECORD+48
    rate=calc(LITERALS[1],calc(call(FRNG),LITERALS[3],2),0)
    put(m,p,calc(read(m,p),calc(rate,read(m,STEP),2),0))
    if floating(read(m,p))<=1.:return m,calls,observations,fcsr
    if not call(LOOKUP,owner,home-44):put(m,home-44,ZERO)
    call(AXIS,calc(read(m,owner+64),LITERALS[6],2),bits(1.),home-32,home-28)
    put(m,home-40,read(m,home-28));put(m,home-36,read(m,home-32)^0x80000000)
    for iteration in range(10):
        call(SAMPLE,owner,player,home-32,home-40,home-56,home-70)
        pitch=call(RNG)%26-41
        speed=calc(calc(call(FRNG),LITERALS[7],2),LITERALS[10],0)
        heading=(read(m,home-70,2)^32768)-32768
        call(VECTOR,heading,pitch,speed,home-68)
        for i in (0,8):
            at=home-68+i
            put(m,at,calc(read(m,at),calc(read(m,read(m,home-44)+i),LITERALS[9],2),1))
        scale=call(FRNG)
        duration=call(RNG)%21+20
        alpha=call(RNG)%101+155
        size=call(FRNG)
        variant=call(FRNG)
        value=calc(scale,LITERALS[11],2)
        width=calc(size,bits(50.),2)
        value=calc(value,LITERALS[12],0)
        width=calc(width,bits(80.),0)
        call(EMIT,home-56,home-68,5,value,duration,alpha,width,int(floating(variant)<floating(LITERALS[13])),
             LITERALS[8],LITERALS[8],1,0,1,0,m[RECORD+12],m[RECORD+1])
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
        args=tuple(map(u32,self.arguments({ENTRY:1,LOOKUP:2,AXIS:4,SAMPLE:6,FRNG:0,RNG:0,VECTOR:4,EMIT:16}[t])))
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
    for first,lookup,step,phase,rm,player in itertools.product(
            (0.,1.,1.0000001192092896,3.),(0,1),(0.,.25,1.),(0,8),range(4),(0,3,255,1)):
        yield Case(first=bits(first),lookup=lookup,step=bits(step),phase=phase,fcsr=rm,player=player)
    for phase,rm in itertools.product((0,8),range(4)):
        for args in (dict(active=0),dict(identity=255),dict(kind=1),dict(kind=255),
                     dict(speed=bits(26.),reference_speed=bits(0.)),dict(speed=bits(26.000002),reference_speed=0),
                     dict(speed=bits(-1.),reference_speed=bits(20.)),dict(speed=bits(-1.),reference_speed=bits(19.))):
            yield Case(phase=phase,fcsr=rm,**args)
        for mode in (1,2,4,8,15):yield Case(mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,20,21,25,26,100,101,255,0x7FFF,0xFFFFFFFF,0x80000000):
        yield Case(integer_draws=(value,),heading=value&65535)
    for v in (0,LITERALS[-1]-1,LITERALS[-1],LITERALS[-1]+1,bits(1.)):
        yield Case(float_draws=(v,))
