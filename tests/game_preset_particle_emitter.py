"""Check slot 31's view mask, two transformed endpoints and particle submissions."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150E114C;FRNG=0x150ADA68;RNG=0x150ADA20
TRANSFORM=0x15145CD0;CREATE=0x15130374;COPY=0x10022EC0
HANDLE=0x60000;RESULT=0x70000
RECORD=0x30000;SOURCE=0x51000;STEP=0x800BE9A4
LAST=0x80082FA0;POOL=0x800A1014
LITERALS=(0x3A83126F,0x3F765BD9,0x3F817796,0x43B28000,0x3A83126F)

@dataclass(frozen=True)
class Case:
    first:int=bits(2.5)
    step:int=bits(1.)
    index:int=0
    last:int=1
    mask:int=1
    success:int=0xFF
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
    m[RECORD+40]=c.index
    put(m,RECORD+44,SOURCE);put(m,RECORD+48,HANDLE);put(m,RECORD+52,c.first)
    put(m,HANDLE+2,c.mask,2);put(m,LAST,u32(c.last))
    m.update({RESULT+i:0xA5 for i in range(2048)})
    for i,v in enumerate(LITERALS):put(m,POOL+4*i,v)
    put(m,STEP,c.step)
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[RECORD+i] for i in range(56)),read(m,STEP),fcsr)

def provider(m,c,t,args,ordinal,home):
    if t==FRNG:
        if c.mode&1 and ordinal==1:
            put(m,STEP,bits(.5));put(m,RECORD+52,bits(2.25))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==TRANSFORM:
        assert args==(SOURCE,home-148,home-156,2)
        for i,base in enumerate((0x800A0FE4,0x800A0FFC)):
            assert read(m,args[1]+4*i)==base+c.index*12
            out=read(m,args[2]+4*i)
            assert out==(home-76,home-140)[i]
            for j,x in enumerate(((3.125,-6.25,1.5),(-.375,.75,14.25))[i]):
                put(m,out+4*j,bits(x+c.index))
    elif t==CREATE:
        assert args[:3]==(home-124,1,4)
        if ordinal==1 and c.mode&2:put(m,RECORD+52,bits(3.25))
        if c.mode&4:put(m,HANDLE+2,0,2);m[RECORD+40]^=1
        return RESULT+(ordinal-1)*256 if c.success&(1<<(ordinal-1)) else 0
    else:
        assert t==COPY and args[1:]==(home-128,4)
        put(m,args[0],read(m,args[1]))
        return args[0]
    return 1

def observe(m,home,fcsr,t):
    # Keep every descriptor byte, including the incoming stack data in unwritten fields.
    state=snapshot(m,home,fcsr)
    if t==TRANSFORM:return state+(tuple(read(m,home-156+4*i)for i in range(4)),)
    if t==CREATE:return state+(tuple(m[home-124+i]for i in range(112)),)
    if t==COPY:return state+(read(m,home-128),)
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
    p=RECORD+52
    rate=calc(bits(204.),calc(call(FRNG),bits(159.),2),0)
    delta=calc(calc(rate,LITERALS[0],2),read(m,STEP),2)
    put(m,p,calc(read(m,p),delta,0))
    if floating(read(m,p))<=1.:
        return m,calls,observations,fcsr
    visible=c.mask&((1<<(c.last+1))-1)
    d=home-124
    if visible:
        for i,x in ((0,0x200005),(4,0),(12,0),(16,0),(36,LITERALS[2]),(84,0),(88,0x1CE05)):
            put(m,d+i,x)
        for i,x in ((8,0x4403),(30,33),(32,7),(34,39)):put(m,d+i,x,2)
        for i,x in enumerate((221,211,205,255,87,85,90,255,255,41)):m[d+20+i]=x
        for i,x in enumerate((6,8,16,255,255,0)):m[d+96+i]=x
        put(m,home-128,LITERALS[1])
        for i,x in enumerate((d+48,home-140,0x800A0FE4+c.index*12,0x800A0FFC+c.index*12)):
            put(m,home-156+4*i,x)
        call(TRANSFORM,SOURCE,home-148,home-156,2)
        delta=[calc(read(m,home-140+i),read(m,d+48+i),1)for i in (0,4,8)]
    for iteration in range(8):
        if visible:
            flags=(call(RNG)&1)*128+(call(RNG)&1)*64
            put(m,d+88,(read(m,d+88)&~192)|flags)
            for i in (60,64,68):put(m,d+i,0)
            put(m,d+10,call(RNG)%17+50,2)
            width=calc(calc(call(FRNG),bits(165.),2),LITERALS[3],0)
            put(m,d+40,width);put(m,d+44,width)
            scale=calc(calc(calc(call(FRNG),bits(195.),2),bits(356.),0),LITERALS[4],2)
            for i,v in enumerate(delta):put(m,d+72+4*i,calc(v,scale,2))
            created=call(CREATE,d,1,4,m[RECORD+12],m[RECORD+1])
            if created:call(COPY,created+168,home-128,4)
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
        elif w>>26==0 and w&63==4:self.r[rd]=u32(self.r[rt]<<(self.r[rs]&31))
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,TRANSFORM:4,FRNG:0,RNG:0,CREATE:5,COPY:3}[t])))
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
    for first,success,step,phase,rm in itertools.product((-1.,0.,1.,1.0000001192092896,2.5,4.25),
            (0,1,2,255),(0.,.25,1.,2.),(0,8),range(4)):
        yield Case(first=bits(first),success=success,step=bits(step),phase=phase,fcsr=rm)
    for mode,phase,rm in itertools.product((1,2,4,8,15),(0,8),range(4)):
        yield Case(mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,16,17,18,33,34,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,),index=value&1,float_draws=(bits(0.),bits(1.)))
    for index,last,mask,phase in itertools.product((0,1),(-1,0,1,2,3,14,15),(0,1,2,4,8,16,32768,65535),(0,8)):
        yield Case(index=index,last=last,mask=mask,phase=phase)
