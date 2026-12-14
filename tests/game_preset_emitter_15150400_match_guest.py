"""Check the preset burst with both original caller setups and linked math helpers."""
from tools.tests.game_preset_emitter_15150400_match_qualify import *
from dataclasses import dataclass,replace
import math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating
RNG,REAL,TRIG,EVENT=0x150ada20,0x150ada68,0x151423d8,0x1513264c
HEADING,COPY=0x15143794,SYMBOLS['memcpy']
WINDOWS={1:(0x150c04c0,0x150c0638),2:(0x150c0690,0x150c07ec)}
ACTOR,ORIENT,RES,SIZES,EXTRA=0x74000,0x72000,0x71000,0x70000,0x73000
signed=lambda x:(U(x)^0x80000000)-0x80000000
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
    truth=sample(rom_bytes(ENTRY,1036))
    return truth,tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS))
ROM=(C/'conker.us.bin').read_bytes()
ELF=(B/'conker/build/conker.us.elf').read_bytes()
PINS=json.loads((B/'fingerprints.json').read_bytes())['inputs']
for n,data in [('conker/conker.us.bin',ROM),('conker/build/conker.us.elf',ELF)]:assert hashlib.sha256(data).hexdigest()==PINS[n]
def rom_bytes(va,size):
    off=va-0x10000000 if va<0x15000000 else va-0x15000000+0x2d4b0 if va<0x80000000 else va-0x80089320+0x22dde0
    raw=ROM[off:off+size]
    if va!=ENTRY and not 0x150c0648<=va<0x150c09b0:
        at=elf_slot_offset(ELF,va,size)
        assert raw==ELF[at:at+size],hex(va)
    return raw
def block(addr,size):return dict(zip(range(addr,addr+size,4),sample(rom_bytes(addr,size))))
RANDOM={**block(RNG,72),**block(REAL,100)}
ANGLES={**block(TRIG,108),**block(HEADING,160)}
COPIER=block(COPY,44)
LITERALS={}
for va,n in [(ANGLE,260),(FACTOR,4),(0x800a0108,8),(0x800a0170,56)]:
    LITERALS.update({va+i:b for i,b in enumerate(rom_bytes(va,n))})
CALLERS={i:sample(rom_bytes(lo,hi-lo))for i,(lo,hi) in WINDOWS.items()}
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
    copier:int=0
    flags:int=1
    payload:int=4
    first:int=255
    second:int=35
    count:int=2
    span:int=0
    duration:int=30
    entries:int=4
    channel:int=0xabcdef01
    param:int=0x87654321
    mutate:int=0
    limit:int=0
def fixture(c):
    sp=STACK+c.phase
    m={sp+i:(i*17+c.seed*29+71)&255 for i in range(-768,512)}
    m.update(LITERALS);put(m,SEED,U(0xa23456fe+c.seed));put(m,SEED+4,U(0x67432109-c.seed))
    for i in range(100):m[INPUT+i]=(i*41+c.seed)&255
    for k,v in ((0,c.count),(4,c.span),(52,0x81234560),(72,RES),(76,SIZES),(80,c.entries),(92,c.payload),(96,EXTRA)):put(m,INPUT+k,U(v))
    for k,v in ((36,-30),(38,c.duration)):put(m,INPUT+k,v&65535,2)
    for i,v in enumerate((-32762,c.first,-45,c.second)):put(m,ORIENT+2*i,v&65535,2)
    for k,x in zip([8,12,16,20,24,28,32,40,44,48,56,60,64,68,84],[1.25,-2.5,3.75,1.5,3.125,-7.,.75,2.,.25,-3.,(0.,.5,2.)[c.seed%3],4.,3.,10.,15.]):put(m,INPUT+k,pack(x))
    for i in range(8):
        put(m,RES+i*4,U(0xdead7fff+i));put(m,SIZES+i*4,pack(1.5-i*.25))
    for i in range(32):m[EXTRA+i]=U(i*7+c.seed)&255
    m[INPUT+88]=c.flags&255;m[INPUT+89]=0xa7
    if c.caller==1:put(m,sp+16,c.channel);put(m,sp+20,c.param)
    if c.caller==2:
        m[ACTOR+1]=c.param&255;m[ACTOR+12]=c.channel&255
        put(m,ACTOR+0x66,4567,2)
        for k,x in [(0x18,1.75),(0x38,-1.25),(0x40,23.5)]:put(m,ACTOR+k,pack(x))
        put(m,ACTOR+0x60,(c.flags&1)<<11);put(m,sp+0x128,pack(-35.))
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
def mutate(m,p,b,i,c):
    if not c.mutate:return
    put(m,p+8,pack(i+5));put(m,p+20,pack(-i-4));put(m,p+48,pack(2+i))
    put(m,p,9);put(m,p+52,U(0x92341000+i));m[p+88]^=1
    put(m,p+92,(0,7,2)[i%3]);put(m,p+96,EXTRA+i)
    put(m,b,128+i,2);put(m,RES,U(0x54321000+i))
def expect(m0,c,home,argv):
    m=dict(m0);p,b,ch,param=argv;req=home-128
    calls=[];counts={t:0 for t in(RNG,REAL,TRIG,HEADING,EVENT,COPY)}
    def call(t,args=()):
        i=counts[t];counts[t]+=1
        if t==EVENT and c.limit and i==c.limit:raise StopLoop
        if t in(RNG,REAL):
            if c.real:
                v=step(m);v=v if t==RNG else mul(pack(v&65535),read(m,FACTOR))
            else:v=bounded(c,i,t==REAL)
            calls.append((t,(v,)));return v
        calls.append((t,args))
        if t==TRIG:return trig(args[0])
        if t==EVENT:
            mutate(m,p,b,i,c)
            return POOL+512*i if (i+c.seed)%3 else 0
    def num(k):return read(m,p+k)
    def choose(addr,n):
        x=call(RNG);get=lambda at:half(read(m,at,2)) if n==2 else read(m,at)
        span=U(get(addr+n)+1)
        if not span:raise SpanBreak
        return U(x%span+get(addr))
    def scalar(k):return add(mul(call(REAL),num(k+4)),num(k))
    def axis(radius,at):
        call(HEADING,(first,second,radius,at))
        a,b1,c1,d=[call(TRIG,(z&255,))for z in (first,first-64,second,second-64)]
        length=mul(radius,c1)
        for j,q in enumerate((mul(length,b1),mul(radius^0x80000000,d),mul(length,a))):put(m,at+j*4,q)
    for k in (28,32,36):put(m,req+k,pack(1))
    for k in (68,92,108,120):put(m,req+k,0)
    put(m,req+80,0x121e9|((m[p+88]&1)<<11))
    for k,v in [(88,0),(96,255),(98,0),(100,0),(101,0),(102,0),(103,0),(104,2),(105,255),(106,0),(112,0)]:m[req+k]=v
    put(m,req+114,12,2);put(m,req+116,21,2)
    reason='return'
    try:
        remaining=choose(p,4)
        while remaining:
            first=U(half(choose(b,2)));second=U(half(choose(b+4,2)))
            special=floating(call(REAL))<floating(num(56))
            m[req+97]=13 if special else 8;m[req+99]=m[p+89] if special else 0
            put(m,req+4,scalar(60))
            for k in (16,20,24):put(m,req+k,mul(call(REAL),pack(360)))
            axis(scalar(20),req+52)
            for k in (64,72):put(m,req+k,add(mul(call(REAL),add(num(48),num(48))),num(48)^0x80000000))
            put(m,req+76,scalar(28));put(m,req+84,choose(p+36,2)&65535,2)
            axis(num(84),req+40)
            for k in range(0,12,4):put(m,req+40+k,add(read(m,req+40+k),num(8+k)))
            pick=call(RNG);length=num(80)
            if not length:raise SpanBreak
            index=4*(pick%length);put(m,req+86,read(m,num(72)+index)&65535,2)
            size=mul(scalar(40),read(m,num(76)+index));put(m,req+12,size);put(m,req+8,size);put(m,req,mul(num(68),size))
            args=(req,3*(m[p+88]&1),255,num(52),num(92),ch&255,param)
            obj=call(EVENT,(args,chunk(m,req,124)))
            if signed(num(92))>0 and obj:
                call(COPY,((obj+368,num(96),num(92)),chunk(m,num(96),num(92))))
            remaining-=1
    except SpanBreak:reason='break'
    except StopLoop:reason='prefix'
    return calls,reason,m
# The 64-bit RNG subset follows the angular request emitter oracle.
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if self.owner.c.caller and pc==WINDOWS[self.owner.c.caller][1]:
            assert self.owner.r[29]==self.owner.home and self.owner.r[31]==pc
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
        if c.copier:linked.update(COPIER)
        entry=ENTRY;code=w;args=(INPUT,ORIENT,c.channel,c.param)
        if c.caller:
            linked.update(zip(range(ENTRY,ENTRY+1036,4),w))
            entry,END=WINDOWS[c.caller];code=CALLERS[c.caller]
            if c.caller==1:args=(INPUT+8,0x41234567,0xabcdef56,c.flags)
            linked[END]=sample(rom_bytes(END,4))[0]
        super().__init__(code,fixture(c),c,entry=entry,s=SYMBOLS,arguments=args,connected=linked)
        self.code=ProviderCode(self.code,self);self.reason='return'
        if c.caller==2:self.r[16]=ACTOR;self.r[14]=0x800a010c
        elif c.caller:pass
        else:self.begin(args)
    def begin(self,a):
        self.arg=a;self.home=self.r[29];self.predict=dict(self.memory);self.target_calls=[]
        self.groups.append((dict(self.memory),self.home,a,self.target_calls))
        self.effect_counts={t:0 for t in(RNG,REAL,TRIG,EVENT,HEADING,COPY)}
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
        a=tuple(map(U,self.arguments({ENTRY:4,RNG:0,REAL:0,TRIG:1,EVENT:7,HEADING:4,COPY:3}[t])))
        self.calls.append((t,a))
        if t==ENTRY:
            self.begin(a)
            h=self.home
            if self.c.caller==1:assert a==(h+52,h+44,self.c.channel&255,self.c.param),a
            else:assert a==(h+176,h+168,self.c.channel&255,self.c.param&255),a
            self.saved=tuple(self.r[k]for k in (*range(16,24),28,29,30));self.saved_f=self.f[20:]
            return
        i=self.effect_counts[t];self.effect_counts[t]+=1
        if t in (RNG,REAL):
            if self.c.real:
                self.provider_returns.add(self.r[31])
                v=step(self.predict)
                if t==REAL:v=mul(pack(v&65535),read(self.memory,FACTOR))
            else:v=bounded(self.c,i,t==REAL)
            a=(v,)
        if t==EVENT:
            if self.c.limit and i==self.c.limit:raise StopLoop
            a=(a,chunk(self.memory,a[0],124));self.effects.append(a)
            mutate(self.memory,self.arg[0],self.arg[1],i,self.c)
        if t==COPY:
            assert self.allocations[-1] and a[0]==self.allocations[-1]+368 and 0<a[2]<=32
            a=(a,chunk(self.memory,a[1],a[2]))
        self.target_calls.append((t,a))
    def hook(self,t):
        for k in range(4):self.put(self.r[29]+4*k,0xb5000000+k,4)
        for k in(1,2,3,*range(4,16),24,25):self.r[k]=0xd5000000+k
        self.f[:20]=[0xa5000000+k for k in range(20)]
        if t==EVENT:
            i=len(self.allocations)
            obj=POOL+512*i if (i+self.c.seed)%3 else 0
            self.allocations.append(obj)
            if obj:store_bytes(self.memory,obj,bytes([0x77])*448)
            self.r[2]=obj
        elif t==COPY:
            a,data=self.target_calls[-1][1]
            store_bytes(self.memory,a[0],data);self.r[2]=a[0]
        elif t in(RNG,REAL):
            v=self.target_calls[-1][1][0]
            if t==RNG:self.r[2]=v
            else:self.f[0]=v
        else:raise AssertionError(hex(t))
        self.hi,self.lo,self.condition=0x1010,0x2020,True
    def check(self):
        try:self.run()
        except CallerReturn:assert self.c.caller
        except SpanBreak:self.reason='break'
        except StopLoop:self.reason='prefix'
        c=self.c
        assert len(self.groups)==1
        start,home,a,events=self.groups[0]
        if c.caller:
            p,b=a[:2]
            assert read(start,p+92)==(4 if c.caller==1 else 0)
            assert read(start,p)==(9 if c.caller==1 else 2)
            assert read(start,p+80)==1 and read(start,b+2,2)==255
        calls,why,m=expect(start,c,home,a)
        assert self.reason==why,(c,self.reason,why)
        assert events==calls,(c,next(((i,x,y)for i,(x,y)in enumerate(zip(events,calls))if x!=y),(len(calls),len(events))))
        for t,x in calls:
            if t==COPY:
                (at,_,n),data=x
                assert chunk(self.memory,at,n)==data and self.memory[at-1]==self.memory[at+n]==0x77
        assert chunk(self.memory,SEED,8)==chunk(m,SEED,8)
        if not c.caller:
            for p,n in ((INPUT,100),(ORIENT,8),(RES,32),(SIZES,32),(EXTRA,32)):assert chunk(self.memory,p,n)==chunk(m,p,n)
        return self
def state(m):return m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.target_calls,m.memory,m.trace,m.current_pc,m.delay_of,m.reason
def cases():
    for phase in (0,8):
        c=Case(phase=phase)
        for name in ('first','second','duration','span'):yield replace(c,**{name:-1})
        yield replace(c,entries=0)
        yield replace(c,count=-1,limit=2)
        for i in range(24):
            yield replace(c,seed=i,count=i%5,span=i%3,mutate=i%2,flags=i,channel=(0,1,255,0xdeadbeef)[i%4],param=U(-i),payload=(-1,0,1,4,7,16)[i%6],copier=i%2)
            yield replace(c,seed=i,count=i%4,real=1,copier=1,flags=i^255)
        for j in (1,2):
            for i in range(6):yield replace(c,seed=i,caller=j,real=i%2,flags=i%2,copier=1)
    for i in range(256):yield Case(flags=i,seed=i,count=1,phase=(i&1)*8)
def main():
    dest=O/'guest-v33.json';assert not dest.exists()
    seen=set();cuts=0;vec=list(cases());breaks=prefix=0;ok=no=0
    programs=streams()
    for c in vec:
        machines=[Machine(w,c).check() for w in programs]
        assert state(machines[0])==state(machines[1])==state(machines[2])
        m=machines[0];seen.update(m.visits);breaks+=m.reason=='break';prefix+=m.reason=='prefix'
        no+=m.allocations.count(0);ok+=sum(bool(p) for p in m.allocations)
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
    miss=[hex(pc)for pc in range(ENTRY,ENTRY+1036,4)if pc not in seen]
    assert miss==['0x151505b4'],miss
    # The likely branch executes its copy in the delay slot and jumps past
    # the duplicate. The taken unconditional branch skips both fallthroughs.
    for w in programs:
        op=lambda va:w[(va-ENTRY)//4]
        assert op(0x1515059c)==0x45020006 and op(0x151505ac)==0x10000003
        assert op(0x151505a0)==op(0x151505b4)==0xa3ac00d1
        assert {0x151505a0,0x151505a4,0x151505b0,0x151505b8}<=seen
        assert all(ENTRY+4*i+4+4*half(word)!=0x151505b4 for i,word in enumerate(w) if word>>26 in (1,4,5,6,7,20,21,22,23) or (word>>26==17 and word>>21&31==8))
    assert set(RANDOM)|set(ANGLES)|set(COPIER)<=seen and ok and no
    row=dict(passed=True,cases=len(vec),executions=len(vec)*3,caller_cases=sum(c.caller>0 for c in vec),actual_RNG_cases=sum(c.real for c in vec),visited=259-len(miss),miss=miss,cuts=cuts,cut_executions=cuts*3,software_breaks=breaks,bounded_prefixes=prefix,real_trig=True,real_copy=True,bounded_factory_success=ok,bounded_factory_failure=no,flag_bytes=256,caller_setup_blocks_only=True,real_heading=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
