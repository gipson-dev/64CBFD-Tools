"""Check the surface burst with its original caller block and linked mathematical helpers."""
from tools.tests.game_surface_burst_151511fc_match_qualify import *
from dataclasses import dataclass,replace
import math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating
RNG,REAL,TRIG,EVENT=0x150ada20,0x150ada68,0x151423d8,0x1513d2f0
ALLOC,COPY=0x15167a68,SYMBOLS['memcpy']
BASIS,NORM,DOT,PLANAR=0x15144e80,0x15145128,0x15144a74,0x15143874
TABLE,ZERO,INIT,BIND,RES,AUX=0x800a4aa0,0x100226f0,0x1513fff4,0x151400d0,0x1515d480,0x1515d440
CALL,END=0x150ba1cc,0x150ba348
INPUT,POOL,ANGLE=0x90000,0xb0000,0x8009a220
SEED,FACTOR=0x800885b0,0x8009f740
U=lambda v:v&0xffffffff
MASK64=(1<<64)-1
half=lambda v:((v&65535)^32768)-32768
pack=lambda x:bits(float(x))
mul=lambda a,b:bits(floating(a)*floating(b))
add=lambda a,b:bits(floating(a)+floating(b))
def sample(data):return struct.unpack('>%dI'%(len(data)//4),data)
def original(name):return sample((O/('original-'+name+'.bin')).read_bytes())
def streams():
    truth=sample(rom_bytes(ENTRY,1140))
    return truth,tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS))
ROM=(C/'conker.us.bin').read_bytes()
ELF=(B/'conker/build/conker.us.elf').read_bytes()
PINS=json.loads((B/'fingerprints.json').read_bytes())['inputs']
for n,data in [('conker/conker.us.bin',ROM),('conker/build/conker.us.elf',ELF)]:assert hashlib.sha256(data).hexdigest()==PINS[n]
def rom_bytes(va,size):
    off=va-0x10000000 if va<0x15000000 else va-0x15000000+0x2d4b0 if va<0x80000000 else va-0x80089320+0x22dde0
    raw=ROM[off:off+size]
    if va!=ENTRY:
        at=elf_slot_offset(ELF,va,size)
        assert raw==ELF[at:at+size],hex(va)
    return raw
def block(addr,size):return dict(zip(range(addr,addr+size,4),sample(rom_bytes(addr,size))))
RANDOM={**block(RNG,72),**block(REAL,100)}
ANGLES={**block(TRIG,108),**block(PLANAR,100),**block(NORM,200),**block(DOT,52)}
FACTORY=block(EVENT,456)
LITERALS={}
for va,n in [(ANGLE,260),(FACTOR,4),(0x8009fe10,28),(0x800a5184,4)]:
    LITERALS.update({va+i:b for i,b in enumerate(rom_bytes(va,n))})
ORIGINAL_CALLER=sample(rom_bytes(CALL,END-CALL))
MAP=json.loads((O/'map-v2.json').read_bytes())
for site in MAP['sites']:
    pc=int(site['pc'],16);pos=int(site['rom'],16);assert ROM[pos:pos+4]==struct.pack('>I',0x0c000000|((ENTRY>>2)&0x3ffffff))
    e=elf_slot_offset(ELF,pc,4);assert (ELF[e:e+4]==ROM[pos:pos+4])==site['production_site_equal']
for n,row in MAP['callers'].items():
    va=int(row['start'],16);size=row['size_words']*4;at=elf_slot_offset(ELF,va,size);raw=ELF[at:at+size]
    assert hashlib.sha256(raw).hexdigest()==row['production_sha256']
    assert (raw==(O/('original-'+n+'.bin')).read_bytes())==row['exact_full_slot']
class CallerReturn(Exception):pass
class SpanBreak(Exception):pass
class StopLoop(Exception):pass
@dataclass(frozen=True)
class Case:
    seed:int=1
    phase:int=0
    caller:int=0
    real:int=0
    factory:int=0
    reject:int=0
    count:int=2
    span:int=0
    duration:int=30
    base:int=65
    channel:int=0xabcdef01
    param:int=0x87654321
    mutate:int=0
    limit:int=0
def fixture(c):
    sp=STACK+c.phase
    m={sp+i:(i*17+c.seed*29+71)&255 for i in range(-768,512)}
    m.update(LITERALS);put(m,SEED,U(0xa23456fe+c.seed));put(m,SEED+4,U(0x67432109-c.seed))
    put(m,0x80082fa0,U(c.seed%5-1))
    for i in range(116):m[INPUT+i]=(i*41+c.seed)&255
    for i,x in enumerate([1.25,-2.5,3.75,1.5,3.125,(-7.,0.,7.)[c.seed%3]]):put(m,INPUT+4+4*i,pack(x))
    for k,x in zip((48,60,64,76,80,84,88,108,112),(502.,1.25,2.5,5.125,-.75,3.25,-4.5,1.5,-7.)):put(m,INPUT+k,pack(x))
    for k,x in zip((0,2,56,58),(c.count,c.span,c.base,c.duration)):put(m,INPUT+k,x&65535,2)
    m[INPUT+72]=243;m[INPUT+73]=(0,10,255)[c.seed%3]
    put(m,INPUT+68,(0,0x800000,0x82000000,0x82800000)[c.seed%4])
    if c.seed%4==0:put(m,INPUT+96,0)
    if c.caller:
        for k,d,n in ((0x110,28,18),(0x124,4,12),(0x130,16,12)):store_bytes(m,sp+k,chunk(m,INPUT+d,n))
        m[sp+0x167]=c.channel&255;put(m,sp+0x168,c.param)
    return m
def chunk(m,p,n):return bytes(m[p+k]for k in range(n))
def store_bytes(m,p,data):
    for i,b in enumerate(data):m[p+i]=b
def step(m):
    v=(read(m,SEED)<<32)|read(m,SEED+4)
    v=((v&1)<<32)^((v>>1)&0xffffffff)^((v<<12)&0xffffffff)
    v^=(v>>20)&4095
    put(m,SEED,v>>32);put(m,SEED+4,U(v));return U(v)
def bounded(c,i,real):
    if real:return pack((0.,-.5,1.,1.25,-.125,.25,.75,-0.)[(i+c.seed)%8])
    return (0,1,2,5,0xffffffff,0x80000000,0x7fffffff)[(i+c.seed)%7]
def trig(a):
    idx=a&63
    if a&64:idx=64-idx
    return read(LITERALS,ANGLE+4*idx)^(0x80000000 if 64<=a<192 else 0)
def basis(c):
    a,b,n=[((3,4,0),(4,-3,0),(0,0,7)),((0,0,0),(0,-4,0),(0,0,2)),((-2,2,1),(1,2,-2),(2,1,2)),((1,0,0),(0,1,0),(0,0,0))][(c.seed//3)%4]
    return [tuple(map(pack,z))for z in(a,b,n)]
def unit(v):
    length=pack(math.sqrt(floating(dot(v,v))))
    return tuple(mul(pack(1/floating(length)),x)for x in v) if length else v
def dot(v,w):return add(add(mul(v[0],w[0]),mul(v[1],w[1])),mul(w[2],v[2]))
def point(m,at):return tuple(read(m,at+4*k) for k in range(3))
def modify(m,p,t,i,c):
    if not c.mutate:return
    if t==EVENT:
        put(m,p+4,pack(i+15));put(m,p+48,pack(i+9));put(m,p+96,0xdead0000+i)
        put(m,p,16,2);put(m,p+100,0xe2340000+i);put(m,p+108,pack(i-5));put(m,p+112,pack(i-2))
        put(m,p+84,pack(10+i));m[p+72]=i+5
def expect(m0,c,p,home,argv):
    m=dict(m0);calls=[];counts={t:0 for t in(RNG,REAL,TRIG,EVENT,BASIS,NORM,DOT,PLANAR)}
    def call(t,args=()):
        i=counts[t];counts[t]+=1
        if t==EVENT and c.limit and i==c.limit:raise StopLoop
        if t in(RNG,REAL):
            if c.real:
                v=step(m);v=v if t==RNG else mul(pack(v&65535),read(m,FACTOR))
            else:v=bounded(c,i,t==REAL)
            calls.append((t,(v,)))
            return v
        calls.append((t,args))
        modify(m,p,t,i,c)
        if t==TRIG:return trig(args[0])
    def field(k):return read(m,p+k)
    def draw(k):
        v=call(RNG);span=U(half(read(m,p+k+2,2))+1)
        if not span:raise SpanBreak
        return half(read(m,p+k,2))+v%span
    def scalar(k):return add(mul(call(REAL),field(k+4)),field(k))
    req,mot=home-152,home-184
    aa,bb,nn=home-16,home-36,home-56
    store_bytes(m,req,chunk(m,p+52,4));store_bytes(m,req+8,bytes(8)+bytes([255])*4)
    store_bytes(m,req+28,chunk(m,p+4,12))
    for k in (52,56,60):put(m,req+k,pack(1))
    put(m,req+64,field(68)|0x8000000);m[req+69]=255
    store_bytes(m,req+70,chunk(m,p+92,2));store_bytes(m,req+84,chunk(m,p+104,4));put(m,mot+16,field(108))
    call(BASIS,(p+28,aa,bb,nn))
    if c.reject:return calls,'return',m
    for x in (aa,bb,nn):call(NORM,(x,x,x-4,x-8))
    call(DOT,(nn,p+16))
    a,b,n=map(unit,basis(c));reverse=floating(dot(n,point(m,p+16)))<0
    n=tuple(mul(x^(0x80000000 if reverse else 0),pack(1000))for x in n)
    put(m,mot+24,0)
    why='return'
    try:
        remaining=U(draw(0))
        while remaining:
            angle=call(RNG)&255;radius=mul(call(REAL),field(48))
            call(PLANAR,(angle,radius,home-196,home-192))
            y=mul(radius,call(TRIG,(angle,)));x=mul(radius,call(TRIG,((angle-64)&255,)))
            speed=scalar(84)
            duration=add(mul(call(REAL),pack(half(read(m,p+58,2)))),pack(half(read(m,p+56,2))))
            put(m,req+4,int(floating(duration))&65535,2)
            size=scalar(60);put(m,req+20,size);put(m,req+24,size)
            for k in (40,44,48):put(m,req+k,mul(call(REAL),pack(360)))
            m[req+68]=(call(RNG)%(m[p+73]+1)+m[p+72])&255
            vel=[mul(add(add(mul(j,x),mul(k,y)),l),speed)for j,k,l in zip(a,b,n)]
            for i,value in enumerate([*vel,scalar(76)]):put(m,mot+4*i,value)
            for k in (20,28):
                spread=field(112)
                put(m,mot+k,add(mul(call(REAL),add(spread,spread)),spread^0x80000000))
            high=call(RNG)&1;variant=(high<<1)+(call(RNG)&1)
            args=(req,TABLE,25,0,0,23,variant,field(96),field(100),32,argv[1]&255,argv[2])
            call(EVENT,(args,chunk(m,req,88),chunk(m,mot,32)))
            remaining-=1
    except SpanBreak:why='break'
    except StopLoop:why='prefix'
    return calls,why,m
# The 64-bit RNG subset follows the angular request emitter oracle.
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if pc==END and self.owner.c.caller:
            assert self.owner.r[29]==STACK+self.owner.c.phase and self.owner.r[31]==pc
            assert self.owner.saved==tuple(self.owner.r[k]for k in (*range(16,24),28,29,30)) and self.owner.saved_f==self.owner.f[20:]
            raise CallerReturn
        if pc in self.owner.provider_returns:
            self.owner.provider_returns.remove(pc)
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.r[r])
        return super().__getitem__(pc)
class Machine(FactoryOracle):
    def __init__(self,w,c):
        self.c=c;self.provider_returns=set();self.groups=[];self.effects=[];self.allocations=[]
        linked=dict(ANGLES)
        if c.real:linked.update(RANDOM)
        if c.factory:linked.update(FACTORY)
        entry=ENTRY;code=w;args=(INPUT,c.channel,c.param)
        if c.caller:
            linked.update(zip(range(ENTRY,ENTRY+1140,4),w))
            entry,code=CALL,ORIGINAL_CALLER
            linked[END]=sample(rom_bytes(END,4))[0]
        super().__init__(code,fixture(c),c,entry=entry,s=SYMBOLS,arguments=args,connected=linked)
        self.code=ProviderCode(self.code,self);self.reason='return'
        if not c.caller:self.begin(args)
    def begin(self,a):
        self.arg=a;self.home=self.r[29];self.predict=dict(self.memory);self.target_calls=[]
        self.groups.append((dict(self.memory),self.home,a,self.target_calls))
        self.effect_counts={t:0 for t in(RNG,REAL,TRIG,EVENT,BASIS,NORM,DOT,PLANAR)}
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op in(42,46):
            self.dispatched_word=w;at=U(self.r[rs]+half(w));k=at&3
            if op==42:self.put(at,self.r[rt]>>(8*k),4-k)
            else:self.put(at&~3,self.r[rt],k+1)
            return
        if op==17 and rs==16 and fn==4:
            self.dispatched_word=w;self.f[sa]=pack(math.sqrt(floating(self.f[rd])));return
        if op==17 and rs==16 and fn==7:
            self.dispatched_word=w;self.f[sa]=self.f[rd]^0x80000000;return
        if op==0 and fn==13:self.dispatched_word=w;raise SpanBreak
        if op==0 and fn==27 and U(self.r[rt])==0:self.lo,self.hi=0xffffffff,U(self.r[rs]);return
        if self.c.real and(RNG<=self.current_pc<RNG+72 or REAL<=self.current_pc<REAL+100):
            if op in(55,63,15,12)or op==0 and fn in(56,58,60,62,63,37,38):
                prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
                try:
                    imm=((w&65535)^32768)-32768
                    if op==15:self.r[rt]=(w&65535)<<16
                    elif op==12:self.r[rt]=self.r[rs]&(w&65535)
                    elif op==55:self.r[rt]=self.get(U(self.r[rs]+imm),8)
                    elif op==63:self.put(U(self.r[rs]+imm),self.r[rt],8)
                    elif fn in(37,38):self.r[rd]=(self.r[rs]|self.r[rt])if fn==37 else(self.r[rs]^self.r[rt])
                    else:
                        value=self.r[rt]&MASK64;shift=sa+(32 if fn in(60,62,63)else 0);self.r[rd]=((value<<shift)if fn in(56,60)else((value^(1<<63))-(1<<63))>>shift if fn==63 else value>>shift)&MASK64
                    self.r[0]=0;return
                finally:self.own_instruction=prior
        return super().execute(w)

    def record_call(self,t):
        a=tuple(map(U,self.arguments({ENTRY:3,RNG:0,REAL:0,TRIG:1,EVENT:12,BASIS:4,NORM:4,DOT:2,PLANAR:4,ALLOC:6,COPY:3,ZERO:2,INIT:3,BIND:2,RES:1,AUX:0}[t])))
        if t==ENTRY:
            self.begin(a)
            assert a==(self.home+112,self.c.channel&255,self.c.param),a
            self.saved=tuple(self.r[k]for k in (*range(16,24),28,29,30));self.saved_f=self.f[20:]
        self.calls.append((t,a))
        if t not in self.effect_counts:return
        i=self.effect_counts[t];self.effect_counts[t]+=1
        if t in (RNG,REAL):
            if self.c.real:
                self.provider_returns.add(self.r[31])
                v=step(self.predict)
                if t==REAL:v=mul(pack(v&65535),read(self.memory,FACTOR))
            else:v=bounded(self.c,i,t==REAL)
            a=(v,)
        elif t==EVENT:
            if self.c.limit and i==self.c.limit:raise StopLoop
            a=(a,chunk(self.memory,a[0],88),chunk(self.memory,self.home-184,32))
            self.effects.append(a)
        self.target_calls.append((t,a))
        modify(self.memory,self.arg[0],t,i,self.c)
    def hook(self,t):
        a=self.calls[-1][1]
        for k in range(4):self.put(self.r[29]+4*k,0xb5000000+k,4)
        for k in(1,2,3,*range(4,16),24,25):self.r[k]=0xd5000000+k
        self.f[:20]=[0xa5000000+k for k in range(20)]
        if t==BASIS:
            if not self.c.reject:
                for where,values in zip(a[1:],basis(self.c)):
                    for j,x in enumerate(values):put(self.memory,where+4*j,x)
            self.r[2]=int(not self.c.reject)
        if t in (ALLOC,EVENT):
            x,req,_=self.effects[-1];i=len(self.allocations)
            flags=int.from_bytes(req[64:68],'big')
            category=0x56 if flags&0x800000 else 0x49 if flags&0x2000000 else 0x1c
            if t==ALLOC:assert a==(category,x[11],304,1,x[10],1+(flags>>31)),(x,a)
            obj=POOL+512*i if (i+self.c.seed)%3 else 0
            self.allocations.append(obj)
            if obj:store_bytes(self.memory,obj,bytes([0x77])*304)
            self.r[2]=obj
        if t in (COPY,ZERO,INIT,BIND,RES,AUX):
            obj=self.allocations[-1];x,req,_=self.effects[-1];assert obj
            if t==COPY:
                assert a==((obj+24,x[0],88) if a[2]==88 else (obj+272,self.home-184,32)),a
                store_bytes(self.memory,a[0],chunk(self.memory,a[1],a[2]));self.r[2]=a[0]
            if t==ZERO:
                assert a==(obj+256,16)
                store_bytes(self.memory,a[0],bytes(16))
            if t==INIT:assert a==(obj+192,req[0],x[6]),a
            if t==BIND:assert a==(obj+192,TABLE),a
            if t==RES:
                assert a==(x[7],) and a[0]
                self.r[2]=0x81238888
            if t==AUX:self.r[2]=0x81234444
        if t in(RNG,REAL):
            v=self.target_calls[-1][1][0]
            if t==RNG:self.r[2]=v
            else:self.f[0]=v
        self.hi,self.lo,self.condition=0x1010,0x2020,True
    def check(self):
        try:self.run()
        except CallerReturn:assert self.c.caller
        except SpanBreak:self.reason='break'
        except StopLoop:self.reason='prefix'
        c=self.c
        assert len(self.groups)==1
        for start,home,a,events in self.groups:
            if c.caller:
                assert chunk(start,a[0]+28,18)==chunk(start,home+0x110,18)
                assert point(start,a[0]+4)==point(start,home+0x124)
                assert point(start,a[0]+16)==(read(start,home+0x130)^0x80000000,0x80000000,read(start,home+0x138)^0x80000000)
            calls,reason,m=expect(start,c,a[0],home,a)
            assert self.reason==reason,(c,self.reason,reason)
            assert events==calls,(c,next(((i,x,y)for i,(x,y)in enumerate(zip(events,calls))if x!=y),(len(calls),len(events))))
        assert len(self.effects)==len(self.allocations)
        assert [a[0] for t,a in self.calls if t==COPY and a[2]==32]==[p+272 for p in self.allocations if p]
        for p,(a,req,mot) in zip(self.allocations,self.effects):
            if not p:continue
            assert chunk(self.memory,p+272,32)==mot
            if c.factory:
                assert chunk(self.memory,p+24,88)==req
                assert chunk(self.memory,p+112,5)==bytes([25,0,0,23,0])
                assert chunk(self.memory,p+256,16)==bytes(16)
                assert read(self.memory,p+156)==a[7] and read(self.memory,p+184)==a[8]
        assert chunk(self.memory,SEED,8)==chunk(m,SEED,8)
        if not c.caller:assert chunk(self.memory,INPUT,116)==chunk(m,INPUT,116)
        return self
def state(m):return m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.target_calls,m.memory,m.trace,m.current_pc,m.delay_of,m.reason
def cases():
    for phase in (0,8):
        c=Case(phase=phase)
        for k in ('span',):
            yield replace(c,**{k:-1})
            yield replace(c,**{k:-2},limit=2)
        yield replace(c,count=-2,limit=2)
        for i in range(24):
            yield replace(c,seed=i,count=i%5,span=i%3,mutate=i%2,channel=(0,1,255,0xdeadbeef)[i%4],base=i*256-120,param=U(-i))
            yield replace(c,seed=i,count=i%4,real=1,factory=1)
        for i in range(12):yield replace(c,seed=i,caller=1,real=i%2,factory=1,reject=i%5==4)
        yield replace(c,reject=1)
def main():
    dest=O/'guest-v33.json';assert not dest.exists()
    seen=set();cuts=0;vec=list(cases());breaks=prefix=0;ok=no=0
    programs=streams()
    for c in vec:
        machines=[Machine(w,c).check() for w in programs]
        assert state(machines[0])==state(machines[1])==state(machines[2])
        m=machines[0];seen.update(m.visits);breaks+=m.reason=='break';prefix+=m.reason=='prefix'
        no+=m.allocations.count(0) if c.factory else 0;ok+=sum(bool(p) for p in m.allocations) if c.factory else 0
    for phase in (0,8):
        for c in (Case(phase=phase,count=0),Case(phase=phase,count=1,mutate=1),Case(phase=phase,span=-1)):
            for cut in range(Machine(programs[0],c).check().all_accesses):
                partial=[]
                for w in programs:
                    m=Machine(w,c);m.cut=cut
                    try:m.run()
                    except AccessBoundary:partial.append(state(m))
                    else:raise AssertionError(cut)
                assert partial[0]==partial[1]==partial[2];cuts+=1
    miss=[hex(pc)for pc in range(ENTRY,ENTRY+1140,4)if pc not in seen]
    assert len(miss)<=1,miss
    assert set(RANDOM)|set(FACTORY)<=seen and ok and no
    row=dict(passed=True,cases=len(vec),executions=len(vec)*3,caller_cases=sum(c.caller>0 for c in vec),actual_RNG_cases=sum(c.real for c in vec),visited=285-len(miss),miss=miss,cuts=cuts,cut_executions=cuts*3,software_breaks=breaks,bounded_prefixes=prefix,real_trig=True,real_factory_success=ok,real_factory_failure=no,real_normalization_dot_and_projection=True,caller_setup_block_only=True,triangle_basis_allocation_copy_bounded=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
