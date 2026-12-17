"""Slot 23 view-angle filtering and ordered color-effect submission."""
from fractions import Fraction
import math
import struct
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32
ENTRY=0x150CD7F8;FRNG=0x150ADA68;RNG=0x150ADA20;ANGLE=0x1514373C;EMIT=0x15152874
RECORD=0x30000;STEP=0x800BE9A4
TABLE=0x80088874;VIEW=0x800DBFF0;INDEX=0x80082FA4;SOURCE=0x51000
POOL=bytes.fromhex('3da3d70a3f7e02fbc121e1b040c0680000000000409faab851eb8520'
                   '3f1999993c8efa353ec90fdc44c9b2ac4516b02341ca666740490fdb'
                   '3e1a9fbf4222f983429d333341c9999abf8dd2f23e4dd2f2')
BASES=(0x3e4ccccc,0x3fa66666,0x40133333,0x40599999,0x40accccd)
K=struct.unpack('>20I',POOL)
RADIUS,SPAN=struct.unpack_from('>dd',POOL,12)

def rounded(value,rm,single=False):
    # The radius pipeline operates on finite, nonnegative normal values or zero.
    assert value>=0
    result=float(value)
    if single:result=floating(bits(result))
    if value==Fraction(result):return result,0
    up=rm==2 and result<value
    down=rm in (1,3) and result>value
    if up or down:
        if single:result=floating(bits(result)+(1 if up else -1))
        else:result=math.nextafter(result,math.inf if up else -math.inf)
    return result,0x1004

@dataclass(frozen=True)
class Case:
    accumulator:int=bits(2.25)
    timestep:int=bits(.25)
    float_draws:tuple=(bits(.5),bits(.25),bits(.75),bits(0.),bits(1.))
    integer_draws:tuple=(0,1,2,4,5,35,36,55,56,0x80000000,0xFFFFFFFF)
    seed:object=None
    mode:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0xAB
    context:int=0xCD
    heading:int=bits(205.)
    multiplier:int=bits(.75)
    player:int=1
    bases:tuple=BASES

def addresses(home):return home-80,home-100
def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update({RECORD+i:0xA5 for i in range(48)})
    put(m,RECORD+14,100,2)
    m[RECORD+12]=c.priority;m[RECORD+1]=c.context
    put(m,RECORD+40,c.accumulator);put(m,RECORD+44,c.multiplier);put(m,STEP,c.timestep)
    put(m,VIEW,SOURCE);put(m,INDEX,c.player)
    for i in range(4):put(m,SOURCE+0x9a0*i+0x380,c.heading if i==c.player else bits(155.))
    for i,v in enumerate(c.bases):put(m,TABLE+4*i,v)
    m.update({0x800A0754+i:v for i,v in enumerate(POOL)})
    return m

def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}

def snapshot(m,home,fcsr):
    d,e=addresses(home)
    return (tuple(m[d+i]for i in range(76)),tuple(m[e+i]for i in range(20)),
            tuple(m[RECORD+i]for i in range(48)),read(m,INDEX),fcsr)

def provider(m,c,t,args,ordinal,home):
    d,e=addresses(home)
    if t==RNG:
        if c.mode&1:put(m,TABLE,bits(1.5))
        return c.integer_draws[(ordinal-1)%len(c.integer_draws)]
    if t==FRNG:
        if c.mode&2:put(m,INDEX,(c.player+ordinal)%4)
        return c.float_draws[(ordinal-1)%len(c.float_draws)]
    if t==ANGLE:
        angle,radius,x,z=args
        assert (x,z)==(d+8,d+16)
        put(m,x,radius^0x80000000);put(m,z,radius)
        if c.mode&4:m[RECORD+12]=(c.priority+ordinal)&255;m[RECORD+1]=c.context^ordinal
        return 0
    assert t==EMIT and args==(d,m[RECORD+12],m[RECORD+1])
    if c.mode&8:put(m,d+24,-31,2)
    if c.mode&16:put(m,RECORD+40,bits(.5))
    return 0

def reference(initial,c,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home;d,e=addresses(home)
    calls=[];observations=[];counts={};fcsr=c.fcsr;seed=c.seed
    def status(flags):
        nonlocal fcsr
        fcsr=(fcsr&~0x3F000)|flags
    def calc(a,b,op):
        value,flags=fp.arithmetic(a,b,op,fcsr&3);status(flags);return value
    def call(t,*args):
        nonlocal seed
        args=tuple(map(u32,args));counts[t]=counts.get(t,0)+1
        calls.append((t,args));observations.append(snapshot(m,home,fcsr))
        if seed is not None and t in (FRNG,RNG):
            from tools.tests.test_game_random_selector_outputs_match import next_seed
            seed=next_seed(seed)
            if t==RNG:return u32(seed)
            return calc(bits(float(seed&65535)),0x37800080,2)
        return provider(m,c,t,args,counts[t],home)
    rate=calc(K[0],read(m,STEP),2)
    value=calc(read(m,RECORD+40),calc(rate,read(m,RECORD+44),2),0)
    put(m,RECORD+40,value)
    if floating(value)>1.:
        for off,v,size in ((24,-23,2),(26,6,2),(48,0,1),(36,K[1],4),(72,K[2],4)):put(m,d+off,v,size)
        for iteration in range(8):
            for i in range(20):m[e+i]=m[TABLE+i]
            index=call(RNG)%5
            angle=calc(calc(call(FRNG),K[7],2),read(m,e+4*index),0)
            ptr=read(m,VIEW)+read(m,INDEX)*0x9A0
            heading=calc(read(m,ptr+0x380),bits(180.),1)
            while floating(heading)>360.:heading=calc(heading,bits(360.),1)
            while floating(heading)<0.:heading=calc(heading,bits(360.),0)
            delta=calc(angle,calc(heading,K[8],2),1)
            if abs(floating(delta))<floating(K[9]):
                draw=call(FRNG)
                height=calc(calc(calc(K[10],draw,2),K[11],0),bits(500.),0)
                put(m,d+12,height)
                product,flags=rounded(Fraction(floating(draw))*Fraction(SPAN),c.fcsr);status(flags)
                wide,flags=rounded(Fraction(product)+Fraction(RADIUS),c.fcsr);status(flags)
                radius,flags=rounded(Fraction(wide),c.fcsr,True);status(flags)
                call(ANGLE,angle,bits(radius),d+8,d+16)
                scaled=floating(calc(calc(calc(angle,K[13],0),K[14],1),K[15],2))
                base=int(scaled);status(0x1004 if base!=scaled else 0)
                for off,v,size in ((0,15,4),(4,20,4),(20,base,2),(22,12,2),(50,550,2),(52,0,2),
                                   (56,bits(15.),4),(60,bits(15.),4),(64,K[12],4),(68,K[12],4),
                                   (28,K[16],4),(32,K[17],4),(40,K[18],4),(44,K[19],4)):
                    put(m,d+off,v,size)
                call(EMIT,d,m[RECORD+12],m[RECORD+1])
            value=calc(read(m,RECORD+40),bits(1.),1);put(m,RECORD+40,value)
            if not floating(value)>1.:break
        else:raise AssertionError('bounded burst exceeded')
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
        op,fmt,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if not ENTRY<=self.current_pc<ENTRY+884:return super().execute(w)
        def wide(i):
            return struct.unpack('>d',struct.pack('>II',self.f[i+1],self.f[i]))[0]
        def save(i,n):
            self.f[i+1],self.f[i]=struct.unpack('>II',struct.pack('>d',n))
        flags=0
        if op==53 and fmt!=29:
            prior=self.own_instruction;self.own_instruction=True
            try:
                a=u32(self.r[fmt]+((w&65535)^32768)-32768);assert a%8==0
                word=self.get(a,8);self.f[rt+1],self.f[rt]=word>>32,u32(word)
            finally:self.own_instruction=prior
            return
        if op==17 and fmt==16 and fn==33:save(fd,floating(self.f[fs]))
        elif op==17 and fmt==17 and fn in (0,2):
            x,y=Fraction(wide(fs)),Fraction(wide(rt))
            result,flags=rounded(x*y if fn==2 else x+y,self.fcsr&3);save(fd,result)
        elif op==17 and fmt==17 and fn==32:
            result,flags=rounded(Fraction(wide(fs)),self.fcsr&3,True);self.f[fd]=bits(result)
        elif op==17 and fmt==16 and fn==5:self.f[fd]=self.f[fs]&0x7fffffff
        elif op==17 and fmt==16 and fn==13:
            v=floating(self.f[fs]);self.f[fd]=u32(int(v));flags=0x1004 if v!=int(v) else 0
        elif op==0 and fn==25:
            product=u32(self.r[fmt])*u32(self.r[rt]);self.lo=u32(product);self.hi=product>>32
            return
        elif op==0 and fn==18:self.r[fs]=self.lo;return
        else:return super().execute(w)
        self.fcsr=(self.fcsr&~0x3F000)|flags
    def record_call(self,t):
        if t==ANGLE:args=(self.f[12],self.f[14],self.r[6],self.r[7])
        else:args=tuple(map(u32,self.arguments({ENTRY:1,FRNG:0,RNG:0,EMIT:3}[t])))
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
    for h,a,step,mode,phase,rm in itertools.product((205.,180.,540.,-575.,962.),
            (0.,1.,1.0000001192092896,2.25,4.25),(0.,.25),(0,1,2,12,16),(0,8),range(4)):
        yield Case(heading=bits(h),accumulator=bits(a),timestep=bits(step),mode=mode,phase=phase,fcsr=rm)
    for i in range(5):
        yield Case(integer_draws=(i,),heading=bits(180.+floating(BASES[i])*180/math.pi),float_draws=(0,bits(.875)))
    for v in (0,1,4,5,0x7fffffff,0x80000000,0xffffffff):
        yield Case(integer_draws=(v,),player=v%4)
    for sign,off,rm in itertools.product((0,0x80000000),(-1,0,1),range(4)):
        yield Case(heading=bits(180.),bases=((K[9]+off)|sign,)*5,float_draws=(0,bits(.625)),fcsr=rm)
    yield Case(multiplier=bits(-1.),accumulator=bits(1.01))
    yield Case(mode=31)

    for h in (180.,540.,900.):
        yield Case(heading=bits(h),float_draws=(0,bits(.625)),integer_draws=(0,))
