"""Model the slot 34 ring emitter, including the suppressed emission loop."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150EFB80;FRNG=0x150ADA68;RNG=0x150ADA20
VECTOR=0x15143794;CREATE=0x1515C2F0
RECORD=0x30000;SOURCE=0x51000;OUTPUT=0x60000
POOL=0x800A1824

@dataclass(frozen=True)
class Case:
    accumulator:int=bits(2.5)
    flags:int=1
    position:tuple=(bits(24.5),bits(-35.25),bits(.875))
    velocity:tuple=(bits(-2.25),bits(4.75),bits(.25))
    float_draws:tuple=(bits(.37),bits(.125),bits(.99),bits(.75),bits(0.),bits(1.))
    integer_draws:tuple=(2,15,0xABCD,30,100,0xFFFFFFFF,256,0x80000001,31,101)
    float_flags:object=None
    mode:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0xAB
    context:int=0xCD
    mask:int=0xFF

def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(48)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,SOURCE);put(m,RECORD+44,c.accumulator)
    m[SOURCE+0x128]=c.flags
    for i,v in enumerate(c.position):put(m,SOURCE+64+4*i,v)
    for i,v in enumerate((.001,-1761.,.001)):put(m,POOL+4*i,bits(v))
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[home-100+i]for i in range(60)),tuple(m[home-40+i]for i in range(28)),
            tuple(m[RECORD+i]for i in range(48)),fcsr)

def provider(m,c,t,args,ordinal,home):
    if t==FRNG:
        if c.mode&1 and ordinal==1:put(m,RECORD+44,bits(2.25))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==VECTOR:
        assert args[3]==home-96
        for j,v in enumerate(c.velocity):put(m,args[3]+4*j,v)
        if c.mode&2:
            m[SOURCE+0x128]=0
            put(m,SOURCE+64,bits(-17.))
            m[RECORD+1]=19
        return 0
    assert t==CREATE and args[:4]==(home-40,0,home-100,0)
    put(m,args[0]+16,10)
    if c.mode&4 and ordinal==1:
        put(m,RECORD+44,bits(1.25))
        m[args[2]+23]=52
    if not c.mask&(1<<(ordinal-1)):return 0
    out=OUTPUT+128*(ordinal-1)
    for i in range(28):m[out+i]=m[args[0]+i]
    for i in range(60):m[out+32+i]=m[args[2]+i]
    return out

def reference(initial,c,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home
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
    p=home-100;h=home-40
    draw=call(FRNG)
    delta=calc(calc(bits(364.),calc(draw,bits(300.),2),0),read(m,POOL),2)
    put(m,RECORD+44,calc(read(m,RECORD+44),delta,0))
    if floating(read(m,RECORD+44))>1.:
        src=read(m,RECORD+40)
        enabled=m[src+0x128]&1
        if enabled:
            for i in range(12):m[h+i]=m[src+64+i]
            put(m,h+14,5,2);put(m,h+16,10)
            for i,v in enumerate((4,2,3,157,114,46,None,0,0,0,0,255,3,36)):
                if v is not None:m[p+20+i]=v
            for off,v,size in ((36,0x200005,4),(40,0x60600,4),(44,12,2),(46,21,2),(48,1,2),
                               (50,0,1),(52,bits(1.),4),(56,255,1),(57,0,1)):
                put(m,p+off,v,size)
        for iteration in range(8):
            if enabled:
                m[h+21]=call(RNG)%3+3
                put(m,h+12,(call(RNG)&15)+40,2)
                put(m,p,calc(calc(call(FRNG),bits(10.),2),bits(22.),0))
                heading=call(RNG)&255
                pitch=call(RNG)%31-55
                speed=calc(calc(call(FRNG),bits(15.),2),bits(25.),0)
                call(VECTOR,heading,pitch,speed,p+4)
                accel=calc(calc(call(FRNG),bits(740.),2),read(m,POOL+4),0)
                put(m,p+16,calc(accel,read(m,POOL+8),2))
                m[p+26]=call(RNG)%101+155
                call(CREATE,h,0,p,0,m[RECORD+12],m[RECORD+1])
            put(m,RECORD+44,calc(read(m,RECORD+44),bits(1.),1))
            if floating(read(m,RECORD+44))<=1.:break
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
        args=tuple(map(u32,self.arguments({ENTRY:1,VECTOR:4,FRNG:0,RNG:0,CREATE:6}[t])))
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
    for acc,flags,phase,rm,mask in itertools.product((-1.,0.,.5,.636,1.,1.5,2.5,4.375),(0,1,2,255),(0,8),range(4),(0,5,255)):
        yield Case(accumulator=bits(acc),flags=flags,phase=phase,fcsr=rm,mask=mask)
    for mode,phase,rm,flags in itertools.product((1,2,4,8,15),(0,8),range(4),(1,0)):
        yield Case(mode=mode,phase=phase,fcsr=rm,flags=flags)
    for value in (0,1,2,3,15,16,30,31,100,101,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,),float_draws=(bits(0.),bits(1.)))
    for offset,flags,rm in itertools.product((-1,0,1),(0,1),range(4)):
        yield Case(accumulator=bits(.636)+offset,flags=flags,float_draws=(bits(0.),),fcsr=rm)
