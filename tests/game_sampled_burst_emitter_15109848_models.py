"""Compare the complete original and private C bodies against a bounded semantic contract."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from dataclasses import dataclass
from collections import Counter
from tools.tests import game_sampled_burst_emitter_15109848_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

EFFECT,POSITION,DIRECTION,MARK=0x200000,0x210000,0x220000,0x230000
RNGF,RNGI,PARTICLE,BURST=(SYMBOLS[n]for n in('func_150ADA68','func_150ADA20','func_15130374','func_15152B38'))
ARITY={RNGF:0,RNGI:0,PARTICLE:5,BURST:3}
CONSTANTS=tuple(SYMBOLS['D_800A'+s]for s in('2634','2638','263C','2640','2644','2648','264C'))
CONSTANT_BITS=(0x4454c000,0x44034000,0x3a83126f,0x3f866666,0x3ff1eb85,0xbf50a3d8,0x3f13b646)
U=lambda x:x&0xffffffff

@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    rm:int=0
    mutation:int=0
    alias:bool=False

def home(c):return STACK+c.phase
def direction(c):return POSITION if c.alias else DIRECTION
def public(m,c):return {a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+256}
def vector(m,p):return tuple(read(m,p+4*i)for i in range(3))
def write_vector(m,p,v):
    for i,w in enumerate(v):put(m,p+4*i,w)
def packet(m,p,n):return bytes(m[p+i]for i in range(n))
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for a,n in((EFFECT-16,96),(POSITION-16,64),(DIRECTION-16,64),(MARK,16)):
        m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    m[EFFECT+1]=(0,1,127,128,255)[c.seed%5];m[EFFECT+12]=(255,128,127,1,0)[c.seed%5]
    write_vector(m,POSITION,map(fp.bits,(1.25+c.seed/16.,-2.5,7.75)))
    if not c.alias:write_vector(m,DIRECTION,map(fp.bits,(-.25,.5,.75+c.seed/256.)))
    for a,w in zip(CONSTANTS,CONSTANT_BITS):put(m,a,w)
    put(m,MARK,0);put(m,MARK+4,0)
    return m

def effects(m,c,t,n,counts,buffers,csr):
    put(m,MARK,n)
    if c.mutation&1 and t==RNGF and counts[t]==1:
        put(m,CONSTANTS[0],fp.bits(851.125));put(m,CONSTANTS[1],fp.bits(524.875))
    if c.mutation&2 and t==RNGI and counts[t]==1:
        m[EFFECT+1]^=0xa5;m[EFFECT+12]^=0x5a
    if c.mutation&4 and t==RNGF and counts[t]==2:
        write_vector(m,POSITION,map(fp.bits,(-8.5,2.25,4.75)))
        write_vector(m,direction(c),map(fp.bits,(.125,-.5,.25)))
    if c.mutation&8 and t==PARTICLE:
        write_vector(m,POSITION,map(fp.bits,(13.25,-14.5,15.75)))
        m[EFFECT+1]^=0x55;m[EFFECT+12]^=0xaa
        for j in range(3,7):put(m,CONSTANTS[j],fp.bits((j-4)*.375))
        put(m,buffers['particle']+0x28,fp.bits(99.5))
    if t==BURST:
        checksum=sum(packet(m,buffers['particle'],112))&0xffffffff
        put(m,MARK+4,checksum)
    if c.mutation&16:csr=(csr&~3)|((c.rm+n)&3)
    result=0xb1000000+n;floating=0xa5000000
    if t==RNGI:
        k=counts[t]
        if k==1:result=(0,15,16,0x7fffffff,0x80000000,0xffffffff)[c.seed%6]
        else:result=(0x8b400100 ^ (c.seed*30))|((c.seed>>(k-2))&1)
    if t==RNGF:
        floating=fp.bits((0.,.25,.5,.75,.999,1.)[(c.seed+counts[t]*3)%6])
    return U(result),floating,csr

def observe(m,c,t,args,buffers,csr):
    canonical=tuple('particle'if v==buffers['particle']else'burst'if v==buffers['burst']else v for v in args)
    contents=packet(m,args[0],112 if t==PARTICLE else 116)if t in(PARTICLE,BURST)else b''
    retained=packet(m,buffers['particle'],112)if t==BURST else b''
    return t,canonical,contents,retained,public(m,c),csr

def reference(initial,c,wrong=None):
    m=dict(initial);csr=c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
    base=home(c)-272;buffers={'particle':base+0xa0,'burst':base+0x28};obs=[];counts=Counter();ordinal=0
    original_position=vector(m,POSITION);original_context=(m[EFFECT+12],m[EFFECT+1])
    def call(t,*args):
        nonlocal csr,ordinal
        args=tuple(map(U,args));obs.append(observe(m,c,t,args,buffers,csr));ordinal+=1;counts[t]+=1
        a,b,csr=effects(m,c,t,ordinal,counts,buffers,csr);return a,b
    def calc(fn,a,b):
        nonlocal csr
        v,csr=fp.calc(fn,a,b,csr);return v
    def store(name,offset,value,size=4):put(m,buffers[name]+offset,value,size)
    _,r=call(RNGF)
    speed=calc(2,r,read(m,CONSTANTS[0]));speed=calc(0,speed,read(m,CONSTANTS[1]));speed=calc(2,speed,read(m,CONSTANTS[2]))
    if wrong=='wrong-speed':speed=calc(2,speed,fp.bits(2.))
    for at,val,n in((0,0x200005,4),(4,0x20000,4),(8,0x4401,2),(0x1d,43,1)):store('particle',at,val,n)
    r,_=call(RNGI);store('particle',10,(r&15)+10,2)
    store('particle',12,0);store('particle',16,0)
    for i in range(0x14,0x1d):store('particle',i,255,1)
    _,r=call(RNGF);extent=calc(0,calc(2,r,fp.bits(25.)),fp.bits(35.))
    store('particle',0x28,extent);store('particle',0x2c,extent)
    pos=original_position if wrong=='cached-position'else vector(m,POSITION)
    for j,w in enumerate(pos):store('particle',0x30+4*j,w)
    for j in range(3):store('particle',0x3c+4*j,0)
    for j in range(3):store('particle',0x48+4*j,calc(2,read(m,direction(c)+4*j),speed))
    for at,val,n in((0x1e,5,2),(0x20,51,2),(0x22,1,2),(0x24,fp.bits(1.),4),(0x54,0,4)):store('particle',at,val,n)
    r,_=call(RNGI);first=64 if r&1 else 0
    r,_=call(RNGI);second=128 if r&1 else 0
    if wrong=='swapped-flags':first=(first!=0)*128;second=(second!=0)*64
    store('particle',0x58,first|second|5|0xc200)
    for at,val in((0x60,6),(0x61,6),(0x62,-1),(0x63,-1),(0x64,-1),(0x65,4)):store('particle',at,val,1)
    slot,context=original_context if wrong=='cached-effect-context'else(m[EFFECT+12],m[EFFECT+1])
    call(PARTICLE,buffers['particle'],1,0,slot,context)
    store('burst',0,1);store('burst',4,4)
    pos=original_position if wrong=='cached-position'else vector(m,POSITION)
    for j,w in enumerate(pos):store('burst',8+4*j,w)
    for j,at in enumerate((0x14,0x18,0x1c,0x20)):store('burst',at,read(m,CONSTANTS[3+j]))
    store('burst',0x24,fp.bits(2.));store('burst',0x28,fp.bits(6.))
    for at,val,n in((0x2c,0,2),(0x2e,255,2),(0x30,-64,2),(0x32,46,2),
        (0x34,4,4),(0x38,3,4),(0x3c,20,2),(0x3e,15,2),(0x40,1,2),
        (0x42,12,1),(0x43,2,1),(0x44,3,1),(0x57,3,1),(0x58,36,1),
        (0x5c,0x200005,4),(0x60,0x60600,4),(0x64,10,2),(0x66,25,2),
        (0x68,1,2),(0x6a,0,1),(0x6c,fp.bits(1.),4),(0x70,-1,1),(0x71,0,1),(0x72,-1,1),(0x73,-1,1)):
        store('burst',at,val,n)
    for at in(*range(0x45,0x49),*range(0x4d,0x51),0x55):store('burst',at,255,1)
    for at in(*range(0x49,0x4d),*range(0x51,0x55),0x56):store('burst',at,0,1)
    slot,context=original_context if wrong=='cached-effect-context'else(m[EFFECT+12],m[EFFECT+1])
    call(BURST,buffers['burst'],slot,context)
    return obs,public(m,c),csr

class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,
            arguments=(EFFECT,POSITION,0,0,0,direction(c)))
        self.c=c;self.fcsr=c.rm|((c.seed&3)<<2)|((c.seed&8)<<20);self.condition=bool(self.fcsr&0x800000)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.counts=Counter();self.observations=[]
        self.buffers={'particle':home(c)-272+0xa0,'burst':home(c)-272+0x28}
    def execute(self,w):
        fmt,ft,fs,fd,fn=w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if w>>26==17 and fmt==16 and fn in(0,2):
            self.f[fd],self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t)
        args=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.observations.append(observe(self.memory,self.c,t,args,self.buffers,self.fcsr));self.counts[t]+=1
    def hook(self,t):
        result,floating,self.fcsr=effects(self.memory,self.c,t,len(self.calls),self.counts,self.buffers,self.fcsr)
        for i in range(max(4,ARITY[t])):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=floating;self.r[2]=result
        self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        want=reference(self.initial,self.c)
        assert (self.observations,public(self.memory,self.c),self.fcsr)==want,(self.c,'semantic contract mismatch')
        assert self.r[29]==home(self.c) and self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:]
        assert self.f[20:]==self.before_f[20:]
        assert [t for t,_ in self.calls]==[RNGF,RNGI,RNGF,RNGI,RNGI,PARTICLE,BURST]
