"""Independent region emitter model with signed bounds and ordered helper calls."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x151082D0;FRNG=0x150ADA68;RNG=0x150ADA20;FACTORY=0x15130280;COPY=0x10022EC0
RECORD=0x30000;OUTPUT=0x60000;STEP=0x800BE9A4
SOURCE=0x51000;ANGLE=0x1514373C
LITERALS=(0x3CF5C290,0x3C23D70B,0x3E19999A,0x40490FDB)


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
    flags:int=1
    region:tuple=(-105,51,317,-27,130)

def addresses(home):return home-264+148,home-264+128
def fixture(c):
    assert not STACK-2048<=SOURCE<STACK+512
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(52)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,c.accumulator);put(m,RECORD+44,SOURCE)
    m[RECORD+48]=c.flags
    if c.flags&1:
        for i,v in enumerate(c.region):put(m,SOURCE+2*i,v&65535,2)
    for i,v in enumerate(LITERALS):put(m,0x800A2450+4*i,v)
    put(m,STEP,c.timestep)
    m.update({OUTPUT+i:0xA5 for i in range(8*192)})
    return m
def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    d,e=addresses(home)
    return (tuple(m[d+i] for i in range(112)),tuple(m[e+i]for i in range(20)),
            tuple(m[RECORD+i]for i in range(52)),read(m,STEP),fcsr)
def provider(m,c,t,args,ordinal,home):
    d,e=addresses(home)
    if t==FRNG:
        if ordinal==1 and c.mode&1:
            put(m,STEP,bits(.5));put(m,RECORD+40,bits(2.5))

        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:
            m[RECORD+0xC]=(c.priority+ordinal)&255;m[RECORD+1]=(c.context^ordinal)&255
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==ANGLE:
        # Use exact synthetic sine and cosine leaves of -1 and +1.
        angle,radius,x,z=args
        assert (x,z)==(d+48,d+56)
        put(m,x,radius^0x80000000);put(m,z,radius)
        if c.mode&16:put(m,SOURCE,ordinal+77,2)
        return 0
    if t==FACTORY:
        assert args==(d,2,0,20,m[RECORD+0xC],m[RECORD+1]),args
        if c.mode&2:m[d+0x14]=(m[d+0x14]+1)&255
        answer=OUTPUT+192*(ordinal-1)if c.allocation_mask&(1<<(ordinal-1))else 0
        if answer:
            for i in range(112):m[answer+16+i]=m[d+i]
            m[answer+0x9C]=0
        return answer
    assert t==COPY and args[1:]==(e,20),args
    for i in range(20):m[args[0]+i]=m[e+i]
    if c.mode&2:put(m,e+16,bits(5.))
    if c.mode&4 and ordinal==1:put(m,RECORD+40,bits(.5))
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
    def signed(i):
        value=read(m,read(m,RECORD+44)+2*i,2)
        return bits(float((value^32768)-32768))
    rate=calc(LITERALS[0],calc(call(FRNG),LITERALS[1],2),0)
    value=calc(read(m,RECORD+40),calc(rate,read(m,STEP),2),0)
    put(m,RECORD+40,value)
    emit=m[RECORD+48]&1
    if floating(value)>1. and emit:
        for off,val,size in ((0,0x200005,4),(4,0x9F0600,4),(8,0x5310,2),(10,300,2),
            (12,0,4),(16,0,4),(28,255,1),(29,116,1),(30,1,2),(32,255,2),(34,1,2),
            (36,bits(1.),4),(92,0,4),(96,6,1),(97,6,1),(98,24,1),(99,255,1),
            (100,255,1),(101,0,1)):put(m,d+off,val,size)
        for i in range(20,27):m[d+i]=255
        for i in range(60,88):m[d+i]=0
        put(m,e+16,0)
    for iteration in range(8):
        if not floating(read(m,RECORD+40))>1.:break
        if emit:
            width=calc(calc(call(FRNG),bits(20.),2),bits(30.),0)
            rise=calc(width,LITERALS[2],2)
            put(m,e,width);put(m,e+4,width);put(m,e+8,rise)
            put(m,e+12,calc(rise,bits(.5),2))
            size=calc(calc(call(FRNG),bits(500.),2),bits(600.),0)
            put(m,d+40,size);put(m,d+44,calc(size,bits(.5),2))
            angle=calc(call(FRNG),LITERALS[3],2)
            angle=calc(angle,angle,0)
            fcsr &= ~0x3F000
            call(ANGLE,angle,signed(3),d+48,d+56)
            for axis in (0,2):
                p=d+48+axis*4
                put(m,p,calc(read(m,p),signed(axis),0))
            draw=call(FRNG)
            put(m,d+52,calc(calc(draw,signed(4),2),signed(1),0))
            put(m,d+88,0xC000|((call(RNG)&1)<<6))
            m[d+27]=128+(call(RNG)&127)
            answer=call(FACTORY,d,2,0,20,m[RECORD+12],m[RECORD+1])
            if answer:call(COPY,answer+168,e,20)
        put(m,RECORD+40,calc(read(m,RECORD+40),bits(1.),1))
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
    def execute(self,w):
        if ENTRY<=self.current_pc<ENTRY+904 and w>>21==0x234 and w&63==32:
            value=self.f[(w>>11)&31]&0xFFFFFFFF
            assert value<=32767 or value>=0xFFFF8000
            self.f[(w>>6)&31]=bits(float((value^0x80000000)-0x80000000))
            self.fcsr &= ~0x3F000
            return
        super().execute(w)
    def record_call(self,t):
        if t==ANGLE:args=(self.f[12],self.f[14],self.r[6],self.r[7])
        else:args=tuple(map(u32,self.arguments({ENTRY:1,FRNG:0,RNG:0,FACTORY:6,COPY:3}[t])))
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

        raise AssertionError((c,'ordered snapshots',first[0], [(k,x,y)for k,(x,y)in enumerate(zip(first[1],first[2])) if x!=y]))
    assert public(m.memory)==public(expected),(c,'public memory')
    assert m.fcsr==fcsr,(c,'FCSR',m.fcsr,fcsr)
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m

def cases():
    for flag,a,step,mask,mode,phase,rm in itertools.product((254,255),(0.,1.,1.0000001192092896,2.25,4.25),
        (0.,.25),(0,0x55,0xFF),(0,3,4,8),(0,8),range(4)):
        yield Case(flags=flag,accumulator=bits(a),timestep=bits(step),allocation_mask=mask,mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,126,127,128,129,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,)*8)
    for zero,rm in itertools.product((0,0x80000000),range(4)):
        yield Case(accumulator=zero,timestep=zero,float_draws=(zero,),fcsr=rm)
    for region,phase,rm in itertools.product(((32767,-32768,32767,0,-32768),(-32768,32767,0,32767,1),(0,0,0,-32768,-1)),(0,8),range(4)):
        yield Case(region=region,mode=16,phase=phase,fcsr=rm)
    yield Case(float_draws=tuple(map(bits, (.875, .625, .125, .375, .75))), mode=11)
