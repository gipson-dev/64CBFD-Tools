"""Run both spray callers, two emitters, RNG, angle lookup and effect construction in the MIPS oracle."""
from tools.tests.game_spray_emitter_15151a38_match_qualify import *
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating
RNG,REAL,TRIG,EVENT=0x150ada20,0x150ada68,0x151423d8,0x15147da0
NEIGHBOR,ALLOC,COPY,BAND=0x15152f70,0x15147a80,SYMBOLS['memcpy'],0x15150178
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
def streams(peer):
    name=PEER if peer else FN
    entry=NEIGHBOR if peer else ENTRY
    truth=sample(rom_bytes(entry,808 if peer else 820))
    return (truth,tuple(bound_blob(*payload(RAW,name),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v41-generated.o',name),SYMBOLS)))
ROM=(C/'conker.us.bin').read_bytes()
ELF=(B/'conker/build/conker.us.elf').read_bytes()
PINS=json.loads((B/'fingerprints.json').read_bytes())['inputs']
for n,data in [('conker/conker.us.bin',ROM),('conker/build/conker.us.elf',ELF)]:assert hashlib.sha256(data).hexdigest()==PINS[n]
def rom_bytes(va,size):
    off=va-0x15000000+0x2d4b0 if va<0x80000000 else va-0x80089320+0x22dde0
    raw=ROM[off:off+size]
    if va!=ENTRY:
        at=elf_slot_offset(ELF,va,size)
        assert raw==ELF[at:at+size],hex(va)
    return raw
def block(addr,size):return dict(zip(range(addr,addr+size,4),sample(rom_bytes(addr,size))))
RANDOM={**block(RNG,72),**block(REAL,100)}
ANGLES=block(TRIG,108)
FACTORY=block(EVENT,280)
LITERALS={}
for va,n in [(ANGLE,260),(FACTOR,4),(0x800a0230,56)]:
    LITERALS.update({va+i:b for i,b in enumerate(rom_bytes(va,n))})
CALLERS={1:(0x150c1f60,sample(rom_bytes(0x150c1f60,816))),2:(0x150c2290,sample(rom_bytes(0x150c2290,404)))}
MAP=json.loads((O/'map-v2.json').read_bytes())
for site in MAP['sites']:
    pc=int(site['pc'],16);pos=int(site['rom'],16);assert ROM[pos:pos+4]==bytes.fromhex('0d45468e')
    e=elf_slot_offset(ELF,pc,4);assert (ELF[e:e+4]==ROM[pos:pos+4])==site['production_site_equal']
for n,row in MAP['callers'].items():
    va=int(row['start'],16);size=row['size_words']*4;at=elf_slot_offset(ELF,va,size);raw=ELF[at:at+size]
    assert hashlib.sha256(raw).hexdigest()==row['production_sha256']
    assert (raw==(O/('original-'+n+'.bin')).read_bytes())==row['exact_full_slot']
class SpanBreak(Exception):pass
class StopLoop(Exception):pass
@dataclass(frozen=True)
class Case:
    seed:int=1
    phase:int=0
    caller:int=0
    real:int=0
    factory:int=0
    peer:int=0
    count:int=2
    span:int=0
    yaw:int=255
    pitch:int=60
    duration:int=30
    entries:int=4
    base:int=65
    channel:int=0xabcdef01
    param:int=0x87654321
    mutate:int=0
    limit:int=0
def fixture(c):
    sp=STACK+c.phase
    m={sp+i:(i*17+c.seed*29+71)&255 for i in range(-768,224)}
    m.update(LITERALS);put(m,SEED,U(0xa23456fe+c.seed));put(m,SEED+4,U(0x67432109-c.seed))
    for i in range(88 if c.peer else 136):m[INPUT+i]=(i*41+c.seed)&255
    for i,x in enumerate([1.25,-2.5,3.75,1.5,3.125,-7.0,-0.75,-4.5,9.125]):put(m,INPUT+4*i,pack(x))
    for i,x in enumerate([c.count,c.span,-32766+c.seed,c.yaw,32764,c.pitch,252,c.entries,c.base,c.duration]):put(m,INPUT+36+2*i,x&65535,2)
    m[INPUT+84]=c.seed;m[INPUT+85]=243
    if not c.peer:m[INPUT+86]=255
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
def modify(m,p,t,i,c):
    if not c.mutate:return
    if t==TRIG:
        put(m,p+28,pack(i/8+1.5));m[p+56]=i+3
        if not c.peer:m[p+85]=i+4
    if t==EVENT:
        put(m,p,pack(i+15));put(m,p+12,pack(i+9));put(m,p+60,0xdead0000+i)
        put(m,p+36,16,2);put(m,p+40,65535-i,2)
        if not c.peer:put(m,p+96,0xe2340000+i);put(m,p+132,0x12560000+i)
def expect(m0,c,p,home,argv):
    m=dict(m0);calls=[];counts={t:0 for t in(RNG,REAL,TRIG,EVENT)}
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
    req,mot,render=home-28,home-60,home-96 if c.peer else p+96
    store_bytes(m,req,chunk(m,p,12));put(m,req+16,1);put(m,req+14,1 if c.peer else m[p+57],2)
    m[mot+24]=m[p+(57 if c.peer else 58)];m[mot+25]=m[p+56];m[mot+26]=m[p+84]
    if c.peer:
        m[mot+27]=m[p+85]
        store_bytes(m,render,struct.pack('>7IBB',0,1,0x160600,3,16,128,32,0,9))
    else:
        store_bytes(m,mot+28,chunk(m,p+128,4));put(m,req+24,field(132))
    why='return'
    try:
        remaining=U(draw(36))
        while remaining:
            yaw,pitch=draw(40),draw(44)
            a,b,d,e=[call(TRIG,(angle&255,))for angle in(pitch,pitch-64,yaw,yaw-64)]
            speed=scalar(28)
            if not c.peer:m[mot+27]=(call(RNG)%(m[p+86]+1)+m[p+85])&255
            m[req+21]=draw(48)&255;put(m,req+12,draw(52)&65535,2)
            horizontal=mul(speed,a)
            for i,value in enumerate([scalar(12),mul(horizontal,e),mul(speed^0x80000000,b),mul(horizontal,d),scalar(20)]):put(m,mot+4*i,value)
            args=(req,mot,0,*(field(i)for i in range(60,84,4)),0 if c.peer else field(88),0 if c.peer else field(92),render,0,argv[1]&255,1 if c.peer else argv[2])
            call(EVENT,(args,chunk(m,req,28),chunk(m,mot,32),chunk(m,render,32)))
            remaining-=1
    except SpanBreak:why='break'
    except StopLoop:why='prefix'
    return calls,why,m
# The 64-bit RNG subset follows the angular request emitter oracle.
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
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
        entry=NEIGHBOR if c.peer else ENTRY;code=w
        args=(INPUT,c.channel) if c.peer else (INPUT,c.channel,c.param)
        if c.caller:
            linked.update(zip(range(ENTRY,ENTRY+820,4),w))
            entry,code=CALLERS[c.caller];args=(c.channel,)
        super().__init__(code,fixture(c),c,entry=entry,s=SYMBOLS,arguments=args,connected=linked)
        self.code=ProviderCode(self.code,self);self.reason='return'
        if not c.caller:self.begin(args)
    def begin(self,a):
        self.arg=a;self.home=self.r[29];self.predict=dict(self.memory);self.target_calls=[]
        self.groups.append((dict(self.memory),self.home,a,self.target_calls))
        self.effect_counts={t:0 for t in(RNG,REAL,TRIG,EVENT)}
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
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
        a=tuple(map(U,self.arguments({ENTRY:3,RNG:0,REAL:0,TRIG:1,EVENT:15,BAND:5,ALLOC:11,COPY:3}[t])))
        if t==ENTRY:
            self.begin(a)
            assert a==(self.home+(104 if self.c.caller==1 else 24),self.c.channel&255,1),a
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
            a=(a,chunk(self.memory,a[0],28),chunk(self.memory,a[1],32),chunk(self.memory,a[11],32))
            self.effects.append(a)
        self.target_calls.append((t,a))
        modify(self.memory,self.arg[0],t,i,self.c)
    def hook(self,t):
        a=self.calls[-1][1]
        for k in range(4):self.put(self.r[29]+4*k,0xb5000000+k,4)
        for k in(1,2,3,*range(4,16),24,25):self.r[k]=0xd5000000+k
        self.f[:20]=[0xa5000000+k for k in range(20)]
        if t==ALLOC:
            x=self.effects[-1][0];i=len(self.allocations)
            assert a==(x[0],72,20,1,0,1,x[9],x[10],x[12],x[13],x[14]),(x,a)
            obj=POOL+512*i if (i+self.c.seed)%3 else 0
            self.allocations.append(obj)
            if obj:
                put(self.memory,obj+152,obj+160)
                store_bytes(self.memory,obj+160,bytes([0x77])*72)
            self.r[2]=obj
        if t==COPY:
            assert a==(self.allocations[-1]+160,self.effects[-1][0][1],32)
            store_bytes(self.memory,a[0],chunk(self.memory,a[1],32));self.r[2]=a[0]
        if t in(RNG,REAL):
            v=self.target_calls[-1][1][0]
            if t==RNG:self.r[2]=v
            else:self.f[0]=v
        self.hi,self.lo,self.condition=0x1010,0x2020,True
    def check(self):
        try:self.run()
        except SpanBreak:self.reason='break'
        except StopLoop:self.reason='prefix'
        c=self.c
        assert len(self.groups)==(2 if c.caller==1 else 1)
        for start,home,a,events in self.groups:
            calls,reason,m=expect(start,c,a[0],home,a)
            assert self.reason==reason,(c,self.reason,reason)
            assert events==calls,(c,next(((i,x,y)for i,(x,y)in enumerate(zip(events,calls))if x!=y),(len(calls),len(events))))
        if c.factory:
            assert len(self.effects)==len(self.allocations)
            for p,(a,req,mot,render) in zip(self.allocations,self.effects):
                if not p:continue
                assert chunk(self.memory,p+160,38)==mot+bytes(v&255 for v in a[3:9])
                assert chunk(self.memory,p+200,32)==render
        assert chunk(self.memory,SEED,8)==chunk(m,SEED,8)
        if not c.caller:assert chunk(self.memory,INPUT,88 if c.peer else 136)==chunk(m,INPUT,88 if c.peer else 136)
        return self
def state(m):return m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.target_calls,m.memory,m.trace,m.current_pc,m.delay_of,m.reason
def cases():
    for phase in (0,8):
        for peer in (0,1):
            c=Case(peer=peer,phase=phase)
            for k in ('span','yaw','pitch','entries','duration'):
                yield replace(c,**{k:-1})
                yield replace(c,**{k:-2},limit=2)
            yield replace(c,count=-2,limit=2)
            for i in range(16):
                yield replace(c,seed=i,count=i%5,span=i%3,mutate=i%2,channel=(0,1,255,0xdeadbeef)[i%4],base=i*256-120,param=U(-i))
                yield replace(c,seed=i,count=i%4,real=1,factory=1)
        for caller in (1,2):
            for i in range(4):yield Case(caller=caller,seed=i,phase=phase,real=i%2,factory=1)
def main():
    dest=O/'guest-v33.json';assert not dest.exists()
    seen=set();cuts=0;vec=list(cases());breaks=prefix=0;ok=no=0
    for peer in (0,1):
        programs=streams(peer)
        for c in vec:
            if peer!=c.peer:continue
            machines=[Machine(w,c).check() for w in programs]
            assert state(machines[0])==state(machines[1])==state(machines[2])
            m=machines[0];seen.update(m.visits);breaks+=m.reason=='break';prefix+=m.reason=='prefix'
            no+=m.allocations.count(0);ok+=sum(bool(p) for p in m.allocations)
        for phase in (0,8):
            for c in (Case(peer=peer,phase=phase,count=0),Case(peer=peer,phase=phase,count=1,mutate=1),Case(peer=peer,phase=phase,duration=-1)):
                for cut in range(Machine(programs[0],c).check().all_accesses):
                    partial=[]
                    for w in programs:
                        m=Machine(w,c);m.cut=cut
                        try:m.run()
                        except AccessBoundary:partial.append(state(m))
                        else:raise AssertionError(cut)
                    assert partial[0]==partial[1]==partial[2];cuts+=1
    miss=[hex(pc) for pc in (*range(ENTRY,ENTRY+820,4),*range(NEIGHBOR,NEIGHBOR+808,4))if pc not in seen]
    assert len(miss)<=1,miss
    assert set(RANDOM)|set(FACTORY)<=seen and ok and no
    row=dict(passed=True,cases=len(vec),executions=len(vec)*3,caller_cases=sum(c.caller>0 for c in vec),actual_RNG_cases=sum(c.real for c in vec),visited=407-len(miss),miss=miss,cuts=cuts,cut_executions=cuts*3,software_breaks=breaks,bounded_prefixes=prefix,real_trig=True,real_factory_success=ok,real_factory_failure=no,allocation_copy_and_band_bounded=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
