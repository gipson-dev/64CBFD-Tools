"""Check the slot 50 oscillating emitter against an independent call and memory model."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150D2924;FRNG=0x150ADA68
AXIS=0x1514373C;TRANSFORM=0x150A7960;EMIT=0x1513D2F0;COPY=0x10022EC0
RECORD=0x30000;STATE=RECORD+40;COMMAND=0x51000;STEP=0x800BE9A4
POOL=0x800A09B0;TABLE=0x800A4AA0;OUTPUT=0x70000
@dataclass(frozen=True)
class Case:
    first:int=bits(2.5)
    age:int=bits(1.)
    step:int=bits(1.)
    rate:int=bits(.5)
    interval:int=bits(2.)
    speed:int=bits(-.375)
    angle:int=bits(.125)
    command:tuple=(-32768,32767,-5,65,-93)
    color:tuple=(240,125,9)
    allocations:int=5
    float_draws:tuple=tuple(bits(v) for v in (.37,.125,.99,.75,0.,1.,.57,.12,.24))
    float_flags:object=None
    mode:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0xAB
    context:int=0xCD

def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(136)})
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    for i,v in enumerate((COMMAND,c.angle,c.rate,c.interval,c.speed,c.first,c.age)):
        put(m,STATE+4*i,v)
    for i,x in enumerate(c.command):put(m,COMMAND+2*i,x,2)
    for i,x in enumerate(c.color):m[STATE+92+i]=x
    for i in range(16):put(m,STATE+28+i*4,bits(i-.5))
    for off in (0,4):put(m,POOL+off,0x3A83126F)
    put(m,STEP,c.step)
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[RECORD+i] for i in range(68)),read(m,STEP),fcsr)

def provider(m,c,t,args,ordinal,home):
    if t==FRNG:
        if c.mode&1:m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==AXIS:
        assert args[2:]==(home-156,home-148)
        put(m,home-156,bits(.375*ordinal));put(m,home-148,bits(-.75*ordinal))
        if c.mode&2:put(m,COMMAND+8,17+ordinal,2)
    elif t==TRANSFORM:
        assert args[0]==STATE+28 and args[4:]==(home-52,home-48,home-44)
        for i,x in enumerate((12.125,-4.,.5)):put(m,args[i+4],bits(x*ordinal))
    elif t==EMIT:
        if c.mode&4 and ordinal==1:
            put(m,STATE+20,bits(3.25));put(m,STATE+12,bits(.25))
            put(m,STATE+4,bits(15.));put(m,STATE+16,bits(.75))
        if c.mode&8:
            put(m,COMMAND+6,-3*ordinal,2);m[STATE+92]=17
        return OUTPUT+ordinal*512 if c.allocations&(1<<(ordinal-1)) else 0
    else:
        assert t==COPY and args[1:]==(home-144,48)
        for i in range(48):m[args[0]+i]=m[args[1]+i]
        return args[0]
    return 0

def observe(m,home,fcsr,t):
    state=snapshot(m,home,fcsr)
    if t==EMIT:return state+(bytes(m[home-92+i] for i in range(88)),)
    if t==COPY:return state+(bytes(m[home-144+i] for i in range(48)),)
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
    def signed(i):return (read(m,COMMAND+2*i,2)^32768)-32768
    def add(x,y):return calc(x,y,0)
    def mul(x,y):return calc(x,y,2)
    def draw(scale,base):return add(mul(call(FRNG),bits(scale)),bits(base))
    a=STATE+20;age=a+4
    put(m,a,add(read(m,a),mul(read(m,STATE+8),read(m,STEP))))
    put(m,age,add(read(m,age),read(m,STEP)))
    desc=home-92;motion=home-144
    if floating(read(m,a))>1.:
        for i,x in enumerate((89,0,90,3,0,22)):m[desc+i]=x
        for off,value in [(8,0),(12,0),(24,bits(1.)),(52,bits(1.)),(56,bits(1.)),(60,bits(1.)),(64,0x26C0000),(72,0)]:
            put(m,desc+off,value)
        for i in range(3):
            m[desc+16+i]=m[STATE+92+i]
            put(m,desc+28+4*i,bits(float(signed(i))))
        for off,val in ((19,255),(69,255),(70,0),(71,6),(76,255)):m[desc+off]=val
        for iteration in range(12):
            timer=calc(bits(22.),read(m,age),1)
            if floating(timer)>0.:
                # The signed radius converts to an exact float in the call delay slot.
                fcsr &= ~0x3F000
                call(AXIS,read(m,STATE+4),bits(float(signed(3))),home-156,home-148)
                call(TRANSFORM,STATE+28,read(m,home-156),bits(float(signed(4))),read(m,home-148),desc+40,desc+44,desc+48)
                put(m,desc+20,draw(25.,50.))
                x=add(draw(1024.,-2560.),bits(2048.))
                y=add(draw(1024.,1536.),bits(2048.))
                ax=draw(768.,768.);ay=draw(768.,768.)
                sx=mul(draw(80.,50.),read(m,POOL))
                sy=mul(draw(80.,50.),read(m,POOL+4))
                for i,v in enumerate((x,y,x,y,ax,ay,0,0,sx,sy,timer,bits(9.))):put(m,motion+4*i,v)
                opacity=floating(mul(bits(9.),timer))
                m[desc+68]=int(opacity)&255 if 0<=opacity<4294967296 else 255
                obj=call(EMIT,desc,TABLE,0,38,0,31,0,0,0,48,m[RECORD+12],m[RECORD+1])
                if obj:call(COPY,obj+272,motion,48)
            angle=add(read(m,STATE+4),read(m,STATE+16))
            prior=calc(read(m,age),read(m,STATE+12),1)
            left=calc(read(m,a),bits(1.),1)
            put(m,STATE+4,angle);put(m,age,prior);put(m,a,left)
            if floating(left)<=1.:break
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
        if w>>26==17 and rs==2 and rd==31:self.r[rt]=self.fcsr
        elif w>>26==17 and rs==6 and rd==31:self.fcsr=self.r[rt]
        elif w>>26==17 and rs==16 and w&63==36:
            assert self.fcsr&3==1
            x=floating(self.f[rd])
            self.f[sh]=u32(int(x))
            if not -2147483648<=x<2147483648:self.fcsr|=0x10040
            elif int(x)!=x:self.fcsr|=0x1004
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,AXIS:4,TRANSFORM:7,FRNG:0,COPY:3,EMIT:12}[t])))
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
    for first,age,step,phase,rm,alloc in itertools.product(
            (0.,1.,1.0000001192092896,3.),(0.,20.,22.,23.),(0.,.25,1.),(0,8),range(4),(0,1,7)):
        yield Case(first=bits(first),age=bits(age),step=bits(step),phase=phase,fcsr=rm,allocations=alloc)
    for mode in range(16):
        for rm in range(4):yield Case(mode=mode,fcsr=rm)
    for v in (0,bits(.125),bits(.5),bits(1.)):
        yield Case(float_draws=(v,))
    for age in (-3e8,-6e8,21.999998,22.,22.000002):
        yield Case(age=bits(age),step=0)
