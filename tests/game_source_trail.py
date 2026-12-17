"""Model the source trail callback with a live, readable source object."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150F1170;FRNG=0x150ADA68;RNG=0x150ADA20;FACTORY=0x15130280;COPY=0x10022EC0
RECORD=0x30000;OUTPUT=0x60000;STEP=0x800BE9A4
SOURCE=0x40000;STEP2=0x800BE9A8
LITERALS=(0x3DDF3B65,0x3E916873,0x3F7C82E0,0x3F83D19A,0x3EAA7EFA,0x3F039581,0x3F27EF9E,0x44008000)


@dataclass(frozen=True)
class Case:
    accumulator:int=bits(2.25)
    timestep:int=bits(.25)
    float_draws:tuple=(bits(.5),bits(.25),bits(.75),bits(0.),bits(1.))
    integer_draws:tuple=(0,1,2,4,5,35,36,55,56,0x80000000,0xFFFFFFFF)
    float_flags:object=None
    allocation_mask:int=0xFF
    mode:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0xAB
    context:int=0xCD
    active:int=1
    identity:int=0xFE
    expected:int=0xFE
    scale:int=bits(.375)
    old:tuple=(bits(1.),bits(-2.),bits(3.))
    current:tuple=(bits(-4.125),bits(3.25),bits(8.75))

def addresses(home):return home-312+168,home-312+152
def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(72)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,SOURCE);m[RECORD+44]=c.expected
    put(m,RECORD+48,c.accumulator);put(m,SOURCE,c.active)
    if c.active:
        m[SOURCE+59]=c.identity
        if c.identity==c.expected:
            for i,v in enumerate(c.current):put(m,SOURCE+20+4*i,v)
    for i,v in enumerate(c.old):put(m,RECORD+52+4*i,v)
    for i,v in enumerate(LITERALS):put(m,0x800A1878+4*i,v)
    put(m,STEP,c.timestep);put(m,STEP2,c.scale)
    m.update({OUTPUT+i:0xA5 for i in range(8*192)})
    return m
def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    d,e=addresses(home)
    return (tuple(m[d+i] for i in range(112)),tuple(m[e+i]for i in range(16)),
            tuple(m[RECORD+i]for i in range(64)),read(m,STEP),read(m,STEP2),fcsr)
def provider(m,c,t,args,ordinal,home):
    d,e=addresses(home)
    if t==FRNG:
        if ordinal==1 and c.mode&1:
            put(m,STEP,bits(.5));put(m,RECORD+48,bits(2.5))
        if ordinal==2 and c.mode&1:put(m,STEP2,bits(-.75))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:
            m[RECORD+0xC]=(c.priority+ordinal)&255;m[RECORD+1]=(c.context^ordinal)&255
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==FACTORY:
        assert args==(d,1,0,16,m[RECORD+0xC],m[RECORD+1]),args
        if c.mode&2:m[d+0x14]=(m[d+0x14]+1)&255
        answer=OUTPUT+192*(ordinal-1)if c.allocation_mask&(1<<(ordinal-1))else 0
        if answer:
            for i in range(112):m[answer+16+i]=m[d+i]
            m[answer+0x9C]=0
        return answer
    assert t==COPY and args[1:]==(e,16),args
    for i in range(16):m[args[0]+i]=m[e+i]
    if c.mode&2:m[e]=(m[e]+1)&255
    if c.mode&4 and ordinal==1:put(m,RECORD+48,bits(.5))
    return args[0]

def reference(initial,c,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home;d,e=addresses(home)
    calls=[];observations=[];counts={};fcsr=c.fcsr
    def calc(a,b,op):
        nonlocal fcsr
        value,flags=fp.arithmetic(a,b,op,fcsr&3);fcsr=(fcsr&~0x3F000)|flags;return value
    def call(t,*args):
        nonlocal fcsr
        args=tuple(map(u32,args));counts[t]=counts.get(t,0)+1
        calls.append((t,args));observations.append(snapshot(m,home,fcsr))
        answer=provider(m,c,t,args,counts[t],home)
        if t==FRNG and c.float_flags is not None:fcsr=(fcsr&~0x3F000)|c.float_flags[(counts[t]-1)%len(c.float_flags)]
        return answer
    src=read(m,RECORD+40)
    if not read(m,src) or m[src+59]!=m[RECORD+44]:
        put(m,RECORD+14,65535,2)
        return m,calls,observations,fcsr
    old=[read(m,RECORD+i) for i in (52,56,60)]
    new=[read(m,src+i) for i in (20,24,28)]
    for i,v in enumerate(new):put(m,RECORD+52+4*i,v)
    delta=[calc(a,b,1) for a,b in zip(new,old)]
    draw=call(FRNG)
    pool = LITERALS
    rate = calc(pool[0], calc(draw, pool[1], 2), 0)
    increment = calc(rate, read(m, STEP), 2)
    put(m,RECORD+48,calc(read(m,RECORD+48),increment,0))
    if floating(read(m,RECORD+48))>1.:
        put(m,e+12,pool[2])
        for off,value,size in ((0,0x200005,4),(4,0,4),(8,0x5103,2),(12,0,4),(16,0,4),
            (0x1C,255,1),(0x1D,108,1),(0x1E,35,2),(0x20,7,2),(0x22,35,2),
            (0x24,pool[3],4),(0x58,0x90DE07,4),(0x60,8,1),(0x61,6,1),
            (0x62,32,1),(0x63,255,1),(0x64,255,1),(0x65,0,1)):put(m,d+off,value,size)
        for i,v in enumerate((221,211,205,255,87,85,90)):m[d+20+i]=v
        for i in range(60,72):m[d+i]=0
        for iteration in range(8):
            t=call(FRNG)
            for i,v in enumerate(delta):
                put(m,d+48+4*i,calc(calc(v,t,2),old[i],0))
            for i,v in enumerate(delta):
                put(m,d+72+4*i,calc(calc(v,read(m,STEP2),2),pool[4],2))
            m[e]=call(RNG)&255;m[e+1]=call(RNG)&255
            m[e+2]=call(RNG)%5+4;m[e+3]=call(RNG)%5+4
            put(m,e+4,calc(call(FRNG),bits(39.),2));put(m,e+8,calc(call(FRNG),bits(39.),2))
            parameter=calc(call(FRNG),pool[5],2)
            put(m,d+0x58,read(m,d+0x58)&~0xC0)
            put(m,d+0x54,calc(parameter,pool[6],0))
            first=0x80 if call(RNG)&1 else 0
            second=0x40 if call(RNG)&1 else 0
            put(m,d+0x58,read(m,d+0x58)|first|second)
            m[d+0x1B]=call(RNG)%71+80;put(m,d+0xA,call(RNG)%31+60,2)
            extent=calc(calc(call(FRNG),pool[7],2),bits(404.),0)
            put(m,d+0x2C,extent);put(m,d+0x28,extent)
            answer=call(FACTORY,d,1,0,16,m[RECORD+0xC],m[RECORD+1])
            if answer:call(COPY,answer+0xA8,e,16)
            put(m,RECORD+48,calc(read(m,RECORD+48),bits(1.),1))
            if not floating(read(m,RECORD+48))>1.:break
        else:raise AssertionError('bounded particle count exceeded')
    return m,calls,observations,fcsr

class Oracle(fp.Oracle):
    def __init__(self,words,c,entry=None,connected=None,memory=None):
        if entry is None:
            entry = ENTRY
        self.c=c;self.home=STACK+c.phase
        FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(RECORD,),connected=connected)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr
        self.counts={};self.observations=[]
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,FRNG:0,RNG:0,FACTORY:6,COPY:3}[t])))
        if t==ENTRY:self.home=self.r[29]
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.counts[t]=self.counts.get(t,0)+1
        self.observations.append(snapshot(self.memory,self.home,self.fcsr))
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

        raise AssertionError((c,'ordered snapshots',first[0]))
    assert public(m.memory)==public(expected),(c,'public memory')
    assert m.fcsr==fcsr,(c,'FCSR',m.fcsr,fcsr)
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m

def cases():
    for scale,a,step,mask,mode,phase,rm in itertools.product((-.375, .8125), (0.,1.,1.0000001192092896,2.25,4.25),
        (0.,.25),(0,0x55,0xFF),(0,3,4,8),(0,8),range(4)):
        yield Case(scale=bits(scale),accumulator=bits(a),timestep=bits(step),allocation_mask=mask,mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,4,5,30,31,70,71,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,)*8)
    for zero,rm in itertools.product((0,0x80000000),range(4)):
        yield Case(accumulator=zero,timestep=zero,float_draws=(zero,),fcsr=rm)


    for phase,rm in itertools.product((0,8),range(4)):
        yield Case(active=0,phase=phase,fcsr=rm)
        yield Case(identity=0,phase=phase,fcsr=rm)
        yield Case(current=Case.old,active=0x80000000,identity=0,expected=0,phase=phase,fcsr=rm)
    yield Case(float_draws=tuple(map(bits, (.875, .625, .125, .375, .75))), mode=11)
