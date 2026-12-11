"""Complete private sprite callback model with bounded opaque providers."""
from tools.experiments.game_radial_sprite_update_151b9964_match import *
from dataclasses import dataclass
from collections import Counter
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, data
from tools.tests.game_animation_timeline_oracle import bits, floating, signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
import itertools, math

ENTRY, SIN, COS, RNG, QUAD, SOUND = 0x151B9964,0x15048A40,0x150489B0,0x150ADA20,0x15171D4C,0x10010F88
RECORD, CLOCK, MARK = 0x30000,0x800BE9E4,0x70000
DECAY, WIDTH, HEIGHT = 0x800AA584,0x800AA588,0x800AA58C
U = lambda v: v & 0xffffffff
H = lambda v: ((v & 65535) ^ 32768) - 32768
F = lambda v: floating(bits(v))

@dataclass(frozen=True)
class Case:
    mode:int=0
    ground:int=20
    y:int=20
    minimum:int=10
    width:int=100
    radius:int=300
    angle:int=17
    ticks:int=1
    velocity:int=-10
    random:tuple=(0,0,0x87654321)
    sine:int=0x3f000000
    cosine:int=0xbf000000
    mutation:int=0
    phase:int=0
    seed:int=0

def corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=Case(seed=n,phase=(n&1)*8,**kw)
        n+=1
        return c
    for angle in range(256):
        yield row(mode=1,angle=angle,ticks=(0,1,2,0x7fffffff,0x80000000,0xffffffff)[angle%6],
                  radius=(-32768,-1,0,1,32767)[angle%5],mutation=angle&63,
                  sine=(bits(-1.0),bits(-0.0),bits(0.0),bits(0.5),bits(1.0))[angle%5],
                  cosine=(bits(-1.0),bits(0.0),bits(0.5),bits(1.0))[angle%4])
    for first,second,mutation in itertools.product((0,14,15,63,64,255),(0,14,15,63,64,255),(0,4,12,36,63)):
        yield row(random=(0x12340000|first,0x87650000|second,0xdeadbeef),mutation=mutation,
                  ground=(-32768,-1,0,1,32767)[n%5],y=-32768)
    for minimum,width,ticks in itertools.product((-32768,-1,0,1,32767),(-32768,-1,0,1,32767),(0,1,0x7fffffff,0x80000000,0xffffffff)):
        yield row(mode=(0,2,-1)[n%3],minimum=minimum,width=width,ticks=ticks,y=32767,ground=-32768)
    for mode,ground,y,velocity in itertools.product((0,1,2,-1),(-32768,-1,0,1,32767),(-32768,-1,0,1,63,64,65,32767),(-32768,-1,0,1,32767)):
        yield row(mode=mode,ground=ground,y=y,velocity=velocity,mutation=n&63)

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-1024,512)}
    m.update({RECORD+i:(i*29+c.seed*11+90)&255 for i in range(80)})
    m[RECORD+1]=(c.seed*7+225)&255
    m[RECORD+12]=(c.seed*3+129)&255
    put(m,RECORD+20,((c.minimum&65535)<<16)|(c.ground&65535))
    put(m,RECORD+24,c.mode)
    for at,value in ((32,-32768),(34,c.y),(36,32767),(42,c.radius),(48,c.velocity),(52,c.width),(54,-123),(56,400)):
        put(m,RECORD+at,value,2)
    m[RECORD+59]=c.angle
    put(m,CLOCK,c.ticks)
    put(m,DECAY,0x3f7d70a4)
    put(m,WIDTH,0x3eaaaaab)
    put(m,HEIGHT,0x3eaaaaab)
    put(m,MARK,0)
    return m

def snapshot(m):
    return (data(m,RECORD,80),read(m,CLOCK),read(m,DECAY),read(m,WIDTH),read(m,HEIGHT),read(m,MARK))

def public(m):
    return {a:v for a,v in m.items() if not STACK-1024<=a<STACK+512}

def trunc(value):
    return U(math.trunc(value)) if math.isfinite(value) and -2147483648.<=value<2147483648. else 0x80000000

def effects(m,c,target,ordinal):
    put(m,MARK,U(read(m,MARK)+1))
    if target in (SIN,COS):
        if c.mutation&1:
            m[RECORD+59]=(m[RECORD+59]+113)&255
            put(m,RECORD+42,-1000,2)
            put(m,RECORD+52,314,2)
            put(m,RECORD+54,-271,2)
        if c.mutation&2:
            put(m,RECORD+24,2)
            put(m,RECORD+20,0x8123fffe)
            put(m,RECORD+34,-1,2)
    if target==RNG and c.mutation&4:
        put(m,RECORD+20,0x7fff1234)
        put(m,RECORD+32,ordinal*73-200,2)
        put(m,RECORD+34,1234,2)
        put(m,RECORD+36,500-ordinal*91,2)
    if c.mutation&8:
        put(m,CLOCK,U(0x80000001+ordinal))
    if c.mutation&16:
        put(m,WIDTH,bits(0.25 if ordinal&1 else -0.5))
        put(m,HEIGHT,bits(-0.25 if ordinal&1 else 0.5))
        put(m,DECAY,bits(0.5))
    if c.mutation&32:
        m[RECORD+1]=(m[RECORD+1]+17)&255
        m[RECORD+12]=(m[RECORD+12]+23)&255

def reference(c,initial=None):
    m=dict(fixture(c) if initial is None else initial)
    calls=[]; observations=[];counts=Counter()
    def call(target,*args):
        a=tuple(map(U,args))
        calls.append((target,a));observations.append(snapshot(m));counts[target]+=1
        effects(m,c,target,counts[target]-1)
        if target==SIN:return c.sine
        if target==COS:return c.cosine
        if target==RNG:return c.random[counts[target]-1]
        return 0xdeadbeef
    orientation=read(m,RECORD+24)
    if orientation==1:
        m[RECORD+59]=U(m[RECORD+59]+read(m,CLOCK)*6)&255
        angle=m[RECORD+59]
        value=F(H(read(m,RECORD+42,2))*floating(read(m,DECAY)))
        put(m,RECORD+42,trunc(value),2)
        radius=F(H(read(m,RECORD+42,2)))
        result=floating(call(SIN,angle))
        value=F(F(F(result+3.0)*radius)*floating(read(m,WIDTH)))
        put(m,RECORD+52,trunc(value),2)
        result=floating(call(COS,angle))
        value=F(F(F(result+3.0)*radius)*floating(read(m,HEIGHT)))
        put(m,RECORD+54,trunc(value),2)
    else:
        minimum=signed(read(m,RECORD+20))>>16
        width=H(read(m,RECORD+52,2))
        if minimum!=width:
            width=signed(U(width-U(read(m,CLOCK)<<2)))
            if width<minimum:width=minimum
            put(m,RECORD+54,width,2)
            put(m,RECORD+52,width,2)
    ground=H(read(m,RECORD+20));y=H(read(m,RECORD+34,2))
    if ground>=y:
        put(m,RECORD+56,0,2)
        if orientation==0:
            if call(RNG)&255<64:
                call(QUAD,bits(F(H(read(m,RECORD+32,2)))),bits(F(ground)),bits(F(H(read(m,RECORD+36,2)))),
                     10,0,19,bits(0.0),0,50,15,256,0,m[RECORD+12],m[RECORD+1])
            if call(RNG)&255<15:
                call(RNG)
                call(SOUND,0x70,5000,0,0,0,H(read(m,RECORD+32,2)),ground,H(read(m,RECORD+36,2)),500,2000)
    elif H(read(m,RECORD+48,2))<0:
        delta=y-ground
        if delta<64:m[RECORD+63]=(delta<<2)&255
    return m,calls,observations

class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.observations=[];self.counts=Counter()
        super().__init__(words,dict(fixture(c) if memory is None else memory),c,
                         entry=entry,arguments=(RECORD,) if arguments is None else arguments,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and (w>>21&31)==16 and w&63==13:
            self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        return super().execute(w)
    def record_call(self,t):
        assert t in (SIN,COS,RNG,QUAD,SOUND),hex(t)
        n=1 if t in (SIN,COS) else 0 if t==RNG else 14 if t==QUAD else 10
        a=list(map(U,self.arguments(n)))
        if t==QUAD:a[:2]=[self.f[12],self.f[14]]
        self.calls.append((t,tuple(a)));self.events.append(('CALL',t,tuple(a)))
        self.observations.append(snapshot(self.memory))
    def hook(self,t):
        self.counts[t]+=1
        effects(self.memory,self.case,t,self.counts[t]-1)
        result=self.case.sine if t==SIN else self.case.cosine if t==COS else self.case.random[self.counts[t]-1] if t==RNG else 0xdeadbeef
        for i in range(14 if t==QUAD else 10 if t==SOUND else 4):
            self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)]
        self.hi,self.lo=0xa5000010,0xa5000011
        if t in (SIN,COS):self.f[0]=result
        else:self.r[2]=result

def words(version):
    return tuple(bound_blob(*payload(O/('candidate-v%d-owner.o'%version),FN),SYMBOLS))

def verify(m,c):
    expected,calls,observations=reference(c)
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert m.observations==observations,(c,'observations',m.observations,observations)
    assert public(m.memory)==public(expected),(c,'memory')
    assert m.r[16:24]==m.before_r[16:24] and m.r[28:]==m.before_r[28:] and m.f[20:]==m.before_f[20:]
