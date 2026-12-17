"""Model the attachment particle callback with a live, readable source object."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150F5C98;FRNG=0x150ADA68;RNG=0x150ADA20;FACTORY=0x15130280;COPY=0x10022EC0
RECORD=0x30000;OUTPUT=0x60000;STEP=0x800BE9A4
SOURCE=0x51000;ATTACHMENT=0x52000;TRANSFORM=0x15145EA4
POINTS=(0x800A1B00,0x800A1B0C)
LITERALS=(0x3E851EB9,0x3E47AE15,0x3F7918C2,0x3F82E05D,0x3E60418A,0x3DB020C5,0x3D27EF9E,0x3D9FBE77)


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
    attachment:int=ATTACHMENT
    start:tuple=(bits(1.),bits(-2.),bits(3.))
    end:tuple=(bits(-4.125),bits(3.25),bits(8.75))

def addresses(home):return home-328+208,home-328+204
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
            put(m,SOURCE+468,c.attachment)
    for i,v in enumerate(LITERALS):put(m,0x800A1B50+4*i,v)
    for i,v in enumerate((0,0,14,0,0,78)):put(m,POINTS[0]+4*i,bits(v))
    for i in range(12):m[0x800A5480+i]=0
    put(m,STEP,c.timestep)
    m.update({OUTPUT+i:0xA5 for i in range(8*192)})
    return m
def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    d,e=addresses(home)
    return (tuple(m[d+i] for i in range(112)),tuple(m[e+i]for i in range(4)),
            tuple(m[RECORD+i]for i in range(52)),read(m,STEP),fcsr)
def provider(m,c,t,args,ordinal,home):
    d,e=addresses(home)
    if t==FRNG:
        if ordinal==1 and c.mode&1:
            put(m,STEP,bits(.5));put(m,RECORD+48,bits(2.5))
            put(m,SOURCE+468,ATTACHMENT+0x80)
        if ordinal==5 and c.mode&1:put(m,STEP,bits(-.75))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:
            m[RECORD+0xC]=(c.priority+ordinal)&255;m[RECORD+1]=(c.context^ordinal)&255
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==TRANSFORM:
        assert ordinal==1 and args==(home-168,home-176,read(m,SOURCE+468)+320,2),args
        for i,point in enumerate((c.start,c.end)):
            src,dst=read(m,args[0]+4*i),read(m,args[1]+4*i)
            assert (src,dst)==(POINTS[i],home-136-12*i)
            for j,v in enumerate(point):put(m,dst+4*j,v)
        return 0
    if t==FACTORY:
        assert args==(d,1,0,4,m[RECORD+0xC],m[RECORD+1]),args
        if c.mode&2:m[d+0x14]=(m[d+0x14]+1)&255
        answer=OUTPUT+192*(ordinal-1)if c.allocation_mask&(1<<(ordinal-1))else 0
        if answer:
            for i in range(112):m[answer+16+i]=m[d+i]
            m[answer+0x9C]=0
        return answer
    assert t==COPY and args[1:]==(e,4),args
    for i in range(4):m[args[0]+i]=m[e+i]
    if c.mode&2:put(m,e,bits(.625))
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
    if not read(m,src+468):return m,calls,observations,fcsr
    draw=call(FRNG)
    pool = LITERALS
    rate = calc(pool[0], calc(draw, pool[1], 2), 0)
    increment = calc(rate, read(m, STEP), 2)
    put(m,RECORD+48,calc(read(m,RECORD+48),increment,0))
    if floating(read(m,RECORD+48))>1.:
        for i in (0,1,2,4,5,6):m[d+20+i]=255 if i<3 else 180
        for i,p in enumerate(POINTS):
            put(m,home-168+4*i,p);put(m,home-176+4*i,home-136-12*i)
        call(TRANSFORM,home-168,home-176,read(m,src+468)+320,2)
        delta=[calc(b,a,1) for a,b in zip(c.start,c.end)]
        put(m,e,pool[2])
        for off,value,size in ((0,0x200005,4),(4,0x9F0600,4),(8,0x5103,2),(12,0,4),(16,0,4),
            (23,255,1),(28,255,1),(29,108,1),(36,pool[3],4),(88,0x84CE07,4),(92,0,4),
            (96,8,1),(97,6,1),(98,16,1),(99,255,1),(100,255,1),(101,0,1),
            (102,255,1),(104,1000,2),(108,bits(1000.),4)):put(m,d+off,value,size)
        for i in range(12):m[d+60+i]=m[0x800A5480+i]
        for iteration in range(8):
            life=call(RNG)%21+20
            for i in (10,30,34):put(m,d+i,life,2)
            put(m,d+32,255//life,2)
            m[d+27]=call(RNG)%26+8
            extent=calc(calc(call(FRNG),bits(70.),2),bits(148.),0)
            put(m,d+40,extent);put(m,d+44,extent)
            put(m,d+84,calc(calc(call(FRNG),pool[4],2),pool[5],0))
            scale=calc(calc(call(FRNG),pool[6],2),pool[7],0)
            for i,v in enumerate(delta):put(m,d+72+i*4,calc(v,scale,2))
            time=calc(call(FRNG),read(m,STEP),2)
            for i,v in enumerate(c.start):put(m,d+48+4*i,calc(calc(read(m,d+72+4*i),time,2),v,0))
            put(m,d+88,read(m,d+88)&~0xC0)
            first=0x80 if call(RNG)&1 else 0
            second=0x40 if call(RNG)&1 else 0
            put(m,d+88,read(m,d+88)|first|second)
            answer=call(FACTORY,d,1,0,4,m[RECORD+0xC],m[RECORD+1])
            if answer:call(COPY,answer+0xA8,e,4)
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
    def execute(self,w):
        rs,rt,rd,sh=(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31
        signed=lambda n:(u32(n)^0x80000000)-0x80000000
        if w>>26==0 and w&63==26:
            a,b=signed(self.r[rs]),signed(self.r[rt])
            assert b and (a,b)!=(-2147483648,-1)
            q=abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
            self.lo,self.hi=u32(q),u32(a-b*q)
        elif w>>26==0 and w&63==18:self.r[rd]=self.lo
        elif w>>26==0 and w&63==3:self.r[rd]=u32(signed(self.r[rt])>>sh)
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,TRANSFORM:4,FRNG:0,RNG:0,FACTORY:6,COPY:3}[t])))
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
    for end,a,step,mask,mode,phase,rm in itertools.product((Case.end, Case.start), (0.,1.,1.0000001192092896,2.25,4.25),
        (0.,.25),(0,0x55,0xFF),(0,3,4,8),(0,8),range(4)):
        yield Case(end=end,accumulator=bits(a),timestep=bits(step),allocation_mask=mask,mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,19,20,21,25,26,27,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,)*8)
    for zero,rm in itertools.product((0,0x80000000),range(4)):
        yield Case(accumulator=zero,timestep=zero,float_draws=(zero,),fcsr=rm)


    for phase,rm in itertools.product((0,8),range(4)):
        yield Case(active=0,phase=phase,fcsr=rm)
        yield Case(identity=0,phase=phase,fcsr=rm)
        yield Case(attachment=0,phase=phase,fcsr=rm)
        yield Case(end=Case.start,active=0x80000000,identity=0,expected=0,phase=phase,fcsr=rm)
    yield Case(float_draws=tuple(map(bits, (.875, .625, .125, .375, .75))), mode=11)
