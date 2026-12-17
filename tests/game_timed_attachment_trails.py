"""Model the timed attachment trail callback with a live, readable source object."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150F64DC;FRNG=0x150ADA68;RNG=0x150ADA20
SOUND=0x10010F88;TRANSFORM=0x15143134;FLASH=0x151602C0;TRAIL=0x15107C1C
RECORD=0x30000;SOURCE=0x51000;ATTACHMENT=0x52000;POINT=0x800A1B30;TICKS=0x800BE9E4

@dataclass(frozen=True)
class Case:
    timer:int=0
    ticks:int=1
    flags:int=0
    coordinates:tuple=(bits(-1.75),bits(29.5),bits(-4096.75))
    point:tuple=(bits(81.25),bits(-1.25),bits(-2.5))
    float_draws:tuple=(bits(.37),bits(.125),bits(.99))
    integer_draws:tuple=(0,8,60,100,0xABCD,42,17,0xFFFFFFFF,256,0x80000001,18,90)
    float_flags:object=None
    mode:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0xAB
    context:int=0xCD
    active:int=1
    identity:int=0xFE
    expected:int=0xFE
    attachment:int=ATTACHMENT

def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(48)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,SOURCE);m[RECORD+44]=c.expected
    put(m,RECORD+46,c.timer,2);put(m,SOURCE,c.active)
    if c.active:
        m[SOURCE+59]=c.identity
        if c.identity==c.expected:
            put(m,SOURCE+468,c.attachment)
            if c.attachment:put(m,SOURCE+148,c.flags)
    for i,v in enumerate(c.coordinates):put(m,SOURCE+20+4*i,v)
    for i,v in enumerate((0,465,-102)):put(m,POINT+4*i,bits(v))
    put(m,TICKS,c.ticks)
    return m
def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def snapshot(m,home,fcsr):
    return (tuple(m[home-48+i]for i in range(36)),tuple(m[RECORD+i]for i in range(48)),read(m,TICKS),fcsr)
def provider(m,c,t,args,ordinal,home):
    if t==FRNG:return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==RNG:
        if c.mode&8 and ordinal in (5,9,13):m[RECORD+12]=ordinal;m[RECORD+1]=255-ordinal
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==SOUND:
        if c.mode&1:put(m,SOURCE+468,ATTACHMENT+128)
    elif t==TRANSFORM:
        assert args==(POINT,home-24,read(m,SOURCE+468))
        for j,v in enumerate(c.point):put(m,args[1]+4*j,v)
        if c.mode&2:m[RECORD+12]=17;m[RECORD+1]=37
    elif t==TRAIL:
        if c.mode&4:put(m,args[11],0);put(m,RECORD+46,17,2)
    else:assert t==FLASH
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
    src=read(m,RECORD+40)
    if not read(m,src) or m[src+59]!=m[RECORD+44]:
        put(m,RECORD+14,65535,2)
        return m,calls,observations,fcsr
    if not read(m,src+468) or read(m,src+148)&2:return m,calls,observations,fcsr
    timer=(read(m,RECORD+46,2)-read(m,TICKS))&65535
    put(m,RECORD+46,timer,2)
    def trunc(word):
        nonlocal fcsr
        value=floating(word)
        fcsr=(fcsr&~0x3F000)|(0x1004 if value!=int(value) else 0)
        return int(value)
    if timer>=32768:
        xyz=[trunc(read(m,src+20+4*i))for i in range(3)]
        call(SOUND,0x679,0x18CE,0,0,0,*xyz,31000,32000)
        count=2+(call(RNG)&1)
        call(TRANSFORM,POINT,home-24,read(m,src+468))
        m[home-32]=3;m[home-31]=255
        put(m,home-30,call(RNG)%9+10,2);m[home-28]=0
        for i in range(3):put(m,home-44+4*i,trunc(read(m,home-24+4*i)))
        call(FLASH,home-32,home-44,call(RNG)%61+60,255,255,255,255,0,0,m[RECORD+12],m[RECORD+1])
        for _ in range(count):
            m[home-48]=m[home-47]=160;m[home-46]=255
            m[home-45]=call(RNG)%101+155
            heading=call(RNG)&255
            pitch=call(RNG)%43-50
            duration=call(RNG)%18+5
            spread=calc(calc(call(FRNG),bits(16.),2),bits(20.),0)
            call(TRAIL,SOURCE,0,POINT,heading,pitch,duration,4,bits(27.),spread,0,2,home-48,m[RECORD+12],m[RECORD+1])
        put(m,RECORD+46,call(RNG)%91+90,2)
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
        if w>>26==17 and rs==16 and w&63==13:
            v=floating(self.f[rd]);self.f[sh]=u32(int(v));self.fcsr=(self.fcsr&~0x3F000)|(0x1004 if v!=int(v) else 0)
        elif w>>26==0 and w&63==26:
            a,b=signed(self.r[rs]),signed(self.r[rt])
            assert b and (a,b)!=(-2147483648,-1)
            q=abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
            self.lo,self.hi=u32(q),u32(a-b*q)
        elif w>>26==0 and w&63==18:self.r[rd]=self.lo
        elif w>>26==0 and w&63==3:self.r[rd]=u32(signed(self.r[rt])>>sh)
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,TRANSFORM:3,FRNG:0,RNG:0,SOUND:10,FLASH:11,TRAIL:14}[t])))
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
    for timer,ticks,phase,rm in itertools.product((-32768,-1,0,1,2,32767),(-1,0,1,2,65535,65536),(0,8),range(4)):
        yield Case(timer=timer,ticks=ticks,phase=phase,fcsr=rm)
    for value,mode,phase,rm in itertools.product((0,1,8,9,17,18,42,43,60,61,90,91,100,101,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF),
            (0,1,2,4,8,15),(0,8),range(4)):
        yield Case(integer_draws=(value,)+Case.integer_draws[1:]+(value,)*4,mode=mode,phase=phase,fcsr=rm)
    for value in (0,1,8,9,17,18,42,43,60,61,90,91,100,101,255,256,0x7FFFFFFF,0x80000000,0xFFFFFFFF):
        yield Case(integer_draws=(value,),float_draws=(bits(0.),bits(1.)))
    for phase,rm in itertools.product((0,8),range(4)):
        yield Case(active=0,phase=phase,fcsr=rm)
        yield Case(identity=0,phase=phase,fcsr=rm)
        yield Case(attachment=0,phase=phase,fcsr=rm)
        yield Case(flags=2,phase=phase,fcsr=rm)
        yield Case(flags=0xFFFFFFFD,active=0x80000000,identity=0,expected=0,phase=phase,fcsr=rm,
                   point=(bits(-3.),bits(2.),0),coordinates=(0,0,0))
