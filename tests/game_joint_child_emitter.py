"""Exercise the eleven child slots, attachment transforms and recycling in slot 19."""
from pathlib import Path
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
root=Path(__file__).resolve().parents[2]

from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits,floating,u32=fp.bits,fp.floating,fp.u32

ENTRY=0x151B0B88;FRNG=0x150ADA68;RNG=0x150ADA20;TRANSFORM=0x15143134
DEPART=0x1513F680;CREATE=0x1513D524;COPY=0x10022EC0;RELEASE=0x151B1918
RECORD=0x30000;OWNER=0x41000;MATRIX=0x50000;CHILD=0x60000;RESULT=0x70000
STEP=0x800BE9A4;TICKS=0x800BE9E4;RATE=0x800BE9A8;STATE=RECORD+40
@dataclass(frozen=True)
class Case:
    active:int=0x555
    pending:float=2.5
    mode:int=0
    success:int=0x7ff
    kind:int=54
    ticks:int=1
    phase:int=0
    fcsr:int=0
    seed:int=5
    float_flags:object=None
    float_draws:tuple=()
    integer_draws:tuple=()
from functools import lru_cache
@lru_cache(None)
def constants():
    rom=(root/'conker/conker.us.bin').read_bytes()
    elf=(root/'conker/build/conker.us.elf').read_bytes()
    m={}
    for addr,size in ((0x800AA12C,352),(0x800AA2E0,16),(0x800AB310,3)):
        off=addr-0x80000000+0x1A4AC0
        at=elf_slot_offset(elf,addr,size)
        assert rom[off:off+size]==elf[at:at+size]
        m.update({addr+i:v for i,v in enumerate(rom[off:off+size])})
    return m
def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    m.update(constants())
    m.update({RECORD+i:0xA5 for i in range(192)})
    put(m,STATE,OWNER);put(m,OWNER,int(c.mode!=1));m[OWNER+59]=2;m[STATE+4]=3 if c.mode==2 else 2
    m[OWNER+4]=c.kind;m[OWNER+116]=0xAF if c.mode==3 else 0xF0
    put(m,OWNER+468,0 if c.mode==4 else MATRIX)
    put(m,STEP,bits(1.));put(m,TICKS,c.ticks);put(m,RATE,bits(.75))
    m[STATE+148]=c.seed%3;put(m,STATE+144,bits(c.pending));put(m,STATE+8,c.active.bit_count())
    for i in range(11):
        a=STATE+12+i*12;p=CHILD+512*i
        put(m,a,p if c.active>>i&1 else 0);put(m,a+4,i%3);put(m,a+8,0)
        for j in range(3):put(m,p+52+4*j,bits(1.5*(i+j+1)))
        put(m,p+88,0x104)
        m.update({RESULT+512*i+272+j:0xA5 for j in range(40)})
        for offset in (64,272):m.update({p+offset+j:0xA5 for j in range(12)})
    return m
def block(m,a,n):return bytes(m[a+i]for i in range(n))
def observe(m,home,fcsr,t):
    return block(m,RECORD,192),fcsr,block(m,home-124,88)if t==CREATE else block(m,home-164,40)if t==COPY else None
def provider(m,c,t,args,n,home):
    if t==FRNG:return c.float_draws[n-1] if c.float_draws else bits((n%7)*.125)
    if t==RNG:return c.integer_draws[n-1] if c.integer_draws else u32(n*0x9e3779b9+c.seed)
    if t==TRANSFORM:
        src,dst,matrix=args
        assert matrix==MATRIX+64*m[src-4]
        for i in range(3):put(m,dst+4*i,bits(n*3.5+i))
    if t==CREATE:
        assert args==(home-124,17,0,0,16,2,40,165,165),args
        return RESULT+(n-1)*512 if c.success>>(n-1)&1 else 0
    if t==COPY:
        assert args[1:]==(home-164,40),args
        for i in range(40):m[args[0]+i]=m[args[1]+i]
        return args[0]
    if t==DEPART:assert args[1:]==(16,27,0,16)
    if t==RELEASE:assert args==(RECORD,)
    return 0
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
            a,b=signed(self.r[rs]),signed(self.r[rt]);assert a>=0 and b==12
            self.lo,self.hi=divmod(a,b)
        elif w>>26==0 and w&63==3:self.r[rd]=u32(signed(self.r[rt])>>sh)
        elif w>>26==17 and rs==16 and w&63==7:self.f[sh]=self.f[rd]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        args=tuple(map(u32,self.arguments({ENTRY:1,TRANSFORM:3,DEPART:5,RELEASE:1,FRNG:0,RNG:0,CREATE:9,COPY:3}[t])))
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



def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}

def reference(initial,c,home=None):
    m=initial.copy()
    home=STACK+c.phase if home is None else home
    calls=[];obs=[];counts={};fcsr=c.fcsr
    def calc(a,b,op):
        nonlocal fcsr
        value,flags=fp.arithmetic(a,b,op,fcsr&3)
        fcsr=(fcsr&~0x3F000)|flags
        return value
    def call(t,*args):
        nonlocal fcsr
        counts[t]=counts.get(t,0)+1
        calls.append((t,args));obs.append(observe(m,home,fcsr,t))
        result=provider(m,c,t,args,counts[t],home)
        if t==FRNG and c.float_flags is not None:fcsr=(fcsr&~0x3F000)|c.float_flags[counts[t]-1]
        return result
    def transform(table,index,dest):
        point=table+index*16
        call(TRANSFORM,point+4,dest,read(m,OWNER+468)+64*m[point])
    if not read(m,OWNER) or m[OWNER+59]!=m[STATE+4]:
        put(m,RECORD+14,65535,2)
        return m,calls,obs,fcsr
    if not read(m,OWNER+468) or m[OWNER+116]&15==15:
        if read(m,STATE+8):call(RELEASE,RECORD)
        return m,calls,obs,fcsr
    free=[]
    for index in range(11):
        slot=STATE+12+12*index
        child=read(m,slot)
        if child:
            for j in range(3):put(m,child+64+j*4,read(m,child+52+j*4))
            transform(0x800AA1DC if m[OWNER+4]==54 else 0x800AA12C,index,child+52)
            ticks=u32(read(m,slot+4)-read(m,TICKS));put(m,slot+4,ticks)
            if ticks<0x80000000:continue
            put(m,child+276,0)
            for j in (0,8):
                diff=calc(read(m,child+52+j),read(m,child+64+j),1)
                put(m,child+272+j,calc(diff,read(m,RATE),2))
            call(DEPART,child,16,27,0,16)
            put(m,child+88,read(m,child+88)|1)
            put(m,slot,0);put(m,STATE+8,read(m,STATE+8)-1)
        put(m,slot+8,free[0] if free else 0)
        free.insert(0,slot)
    if not free:return m,calls,obs,fcsr
    rate=calc(call(FRNG),bits(307.),2)
    delta=calc(calc(rate,bits(.001),2),read(m,STEP),2)
    p=STATE+144
    put(m,p,calc(read(m,p),delta,0))
    if floating(read(m,p))<=1.:return m,calls,obs,fcsr
    put(m,free[-1]+8,free[0])
    d=home-124;b=home-164
    m[d]=m[0x800AB310+m[STATE+148]];put(m,d+2,4097,2)
    put(m,d+4,52+call(RNG)%51,2)
    for j in (8,12,16,40,44,48,64):put(m,d+j,0)
    m[d+19]=255
    for j in (52,56,60):put(m,d+j,bits(1.))
    m[b+16]=m[b+17]=0;m[b+37]=m[STATE+148];m[b+36]=call(RNG)&1
    for j,v in enumerate((5.,25.,2.,8.)):put(m,b+20+j*4,bits(v))
    put(m,d+20,0);put(m,d+24,0)
    while free and floating(read(m,p))>1.:
        n=call(RNG)%len(free)
        free=free[n:]+free[:n]
        slot=free[0]
        m[d+69]=100+call(RNG)%101;m[d+68]=155+call(RNG)%101
        m[b+18]=4+call(RNG)%5;m[b+19]=4+call(RNG)%5
        scale=calc(calc(call(FRNG),bits(506.),2),bits(-703.),0)
        put(m,b+12,calc(scale,bits(.001),2))
        transform(0x800AA12C,(slot-STATE-12)//12,d+28)
        for j in (0,4,8):put(m,d+40+j,read(m,d+28+j))
        call(RNG)
        child=call(CREATE,d,17,0,0,16,2,40,m[RECORD+12],m[RECORD+1])
        put(m,slot,child)
        if child:
            call(COPY,child+272,b,40)
            put(m,slot+4,20+call(RNG)%31)
            put(m,free[-1]+8,free[1%len(free)])
            free.pop(0)
            put(m,STATE+8,read(m,STATE+8)+1)
        put(m,p,calc(read(m,p),bits(1.),1))
    return m,calls,obs,fcsr

def cases():
    for mode,mask,seed in itertools.product(range(5),(0,0x555),range(6)):
        yield Case(mode=mode,active=mask,seed=seed)
    for mask,rate,success,ticks,kind,phase,rm in itertools.product((0,1,0x7ff,0x555),(0.,1.,2.25,13.),(0,0x555),(0,1,4),(54,12),(0,8),range(4)):
        yield Case(active=mask,pending=rate,success=success,ticks=ticks,kind=kind,phase=phase,fcsr=rm)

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
