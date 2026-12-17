"""Model slot 36's owner checks, tint and two independent emission accumulators."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150B54A8;FRNG=0x150ADA68;RNG=0x150ADA20
TINT=0x1502EA98;TRAIL=0x15107700;BURST=0x15107B78
RECORD=0x30000;SOURCE=0x51000;STEP=0x800BE9A4
POOL=0x8009FC20
LITERALS=(0x3E83126F,0x3E978D50,0x3E560419,0x3E3C6A80)

@dataclass(frozen=True)
class Case:
    first:int=bits(2.5)
    second:int=bits(2.25)
    step:int=bits(1.)
    active:int=1
    identity:int=254
    expected:int=254
    status:int=0
    tint:int=0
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
    put(m,RECORD+48,c.first);put(m,RECORD+52,c.second)
    put(m,SOURCE,c.active)
    if c.active:
        m[SOURCE+59]=c.identity
        if c.identity==c.expected:m[SOURCE+4]=c.status
    m.update({SOURCE+160+i:0xA5 for i in range(7)})
    m[SOURCE+164]=c.tint
    for i,v in enumerate(LITERALS):put(m,POOL+4*i,v)
    put(m,STEP,c.step)
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[home-12+i]for i in range(4)),tuple(m[RECORD+i]for i in range(56)),
            tuple(m[SOURCE+160+i]for i in range(7)),read(m,STEP),fcsr)

def provider(m,c,t,args,ordinal,home):
    if t==TINT:
        assert args==(SOURCE,255,255,255,30,0,10)
        if m[SOURCE+164] not in (6,7):
            put(m,SOURCE+160,0x1EFFFFFF);m[SOURCE+165]=0;m[SOURCE+166]=10
        m[SOURCE+164]=6
        return 0
    if t==FRNG:
        if c.mode&1 and ordinal==1:
            put(m,STEP,bits(.5));put(m,RECORD+48,bits(2.25))
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8:m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==TRAIL:
        assert args[9]==home-12
        if c.mode&2:
            put(m,home-12,0);put(m,STEP,bits(.25));put(m,RECORD+52,bits(3.125))
        if c.mode&4 and ordinal==1:put(m,RECORD+48,bits(1.25))
        return 0x60000
    assert t==BURST
    if c.mode&4 and ordinal==1:put(m,RECORD+52,bits(.75))
    return 0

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
    owner=read(m,RECORD+40)
    if not read(m,owner) or m[RECORD+44]!=m[owner+59] or m[owner+4]==255:
        put(m,RECORD+14,65535,2)
        return m,calls,observations,fcsr
    call(TINT,owner,255,255,255,30,0,10)
    for channel in range(2):
        p=RECORD+48+4*channel
        draw=call(FRNG)
        a,b=LITERALS[2*channel:2*channel+2]
        rate=calc(a,calc(draw,b,2),0)
        delta=calc(rate,read(m,STEP),2)
        put(m,p,calc(read(m,p),delta,0))
        for iteration in range(8):
            if floating(read(m,p))<=1.:break
            if not channel:
                m[home-12]=186;m[home-11]=210;m[home-10]=255
                m[home-9]=call(RNG)%126+130
            heading=call(RNG)&255
            pitch=call(RNG)%101-63
            if channel:
                call(BURST,owner,heading,pitch,m[RECORD+12],m[RECORD+1])
            else:
                duration=(call(RNG)&15)+15
                spread=calc(calc(call(FRNG),bits(75.),2),bits(35.),0)
                call(TRAIL,owner,heading,pitch,duration,4,bits(129.),spread,0,1,home-12,m[RECORD+12],m[RECORD+1])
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
        args=tuple(map(u32,self.arguments({ENTRY:1,TINT:7,FRNG:0,RNG:0,TRAIL:12,BURST:5}[t])))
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
    for first,second,step,phase,rm in itertools.product((-1.,0.,1.,1.0000001192092896,2.5,4.25),
            (0.,1.,1.0000001192092896,2.125,4.5),(0.,.25,1.,2.),(0,8),range(4)):
        yield Case(first=bits(first),second=bits(second),step=bits(step),phase=phase,fcsr=rm)
    for mode,tint,phase,rm in itertools.product((1,2,4,8,15),(0,6,7),(0,8),range(4)):
        yield Case(mode=mode,tint=tint,phase=phase,fcsr=rm)
    for value in (0,1,15,16,62,63,100,101,125,126,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,),float_draws=(bits(0.),bits(1.)))
    for phase,rm in itertools.product((0,8),range(4)):
        yield Case(active=0,phase=phase,fcsr=rm)
        yield Case(identity=0,phase=phase,fcsr=rm)
        yield Case(status=255,phase=phase,fcsr=rm)
        yield Case(active=0x80000000,identity=0,expected=0,status=254,phase=phase,fcsr=rm)
    # This second draw distinguishes 0x3E3C6A80 from the adjacent 0.184f literal.
    yield Case(first=0,second=0,float_draws=(bits(.5),bits(.4578469395637512)))
