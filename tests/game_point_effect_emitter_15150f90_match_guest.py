"""Run retail, raw and padded point emitters against both frame callers and actual ROM RNGs."""
from tools.tests.game_point_effect_emitter_15150f90_match_qualify import *
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating
RNG,REAL,VECTOR,EVENT=0x150ada20,0x150ada68,0x15143794,0x1518a3c0
PICK,EMIT=0x15146890,0x15153634
ACTOR,POS,INPUT=0x90000,0x80000,0xa0000
SEED,FACTOR=0x800885b0,0x8009f740
U=lambda v:v&0xffffffff
MASK64=(1<<64)-1
half=lambda v:((v&65535)^32768)-32768
pack=lambda x:bits(float(x))
mul=lambda a,b:bits(floating(a)*floating(b))
add=lambda a,b:bits(floating(a)+floating(b))
def sample(data):return struct.unpack('>%dI'%(len(data)//4),data)
def original(name):return sample((O/('original-'+name+'.bin')).read_bytes())
CALLERS={1:(0x15146a98,original('caller-a')),2:(0x151bf0c8,original('caller-b'))}
for i,owner in [(1,'173D40'),(2,'1E73B0')]:
    entry,w=CALLERS[i]
    assert tuple(bound_blob(*payload(B/('conker/build/src/game/generated_'+owner+'.c.o'),'func_%08X'%entry),SYMBOLS))==w
def streams():
    return (original('target'),tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)))
def providers():
    rom=(C/'conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    out={};literals={}
    for va,n in [(RNG,72),(REAL,100),(FACTOR,4),(0x800a5708,24),(0x800aa8e8,40)]:
        pos=va-0x15000000+0x2d4b0 if va<0x80000000 else va-0x80089320+0x22dde0
        raw=rom[pos:pos+n];base=elf_slot_offset(elf,va,n)
        assert raw==elf[base:base+n],hex(va)
        if va<0x80000000:out.update(zip(range(va,va+n,4),sample(raw)))
        else:literals.update({va+i:b for i,b in enumerate(raw)})
    return out,literals
PROGRAMS,LITERALS=providers()
class SpanBreak(Exception):pass
class StopLoop(Exception):pass
@dataclass(frozen=True)
class Case:
    seed:int=1
    phase:int=0
    caller:int=0
    real:int=0
    count:int=2
    span:int=0
    first:int=255
    second:int=60
    duration:int=30
    base:int=65
    alt:int=0xabcdef01
    mode:int=0x989800ff
    param:int=0x87654321
    mutate:int=0
    skip:int=0
    limit:int=0
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*29+71)&255 for i in range(-640,128)}
    m.update(LITERALS);put(m,SEED,U(0xa23456fe+c.seed));put(m,SEED+4,U(0x67432109-c.seed))
    put(m,ACTOR+0x1d4,0 if c.skip else POS)
    for i in range(68):m[INPUT+i]=(i*41+c.seed)&255
    put(m,INPUT,U(c.count));put(m,INPUT+4,U(c.span))
    for off,val in [(8,1.25),(12,-2.5),(16,3.75),(20,1.5),(24,-.625),(36,13),(40,7.875),(44,8.25),(48,-1),(52,1.25),(56,-.125)]:
        put(m,INPUT+off,pack(val))
        if off<20:put(m,POS+off-8,pack(val))
    for off,val in [(28,-32766+c.seed),(30,c.first),(32,-50),(34,c.second),(62,c.base),(64,c.duration)]:put(m,INPUT+off,val&65535,2)
    m[INPUT+60]=(3+c.seed*17)&255
    return m
def vector(m,p):return tuple(read(m,p+i)for i in(0,4,8))
def step(m):
    v=(read(m,SEED)<<32)|read(m,SEED+4)
    v=((v&1)<<32)^((v>>1)&0xffffffff)^((v<<12)&0xffffffff)
    v^=(v>>20)&4095
    put(m,SEED,v>>32);put(m,SEED+4,U(v));return U(v)
def bounded(c,i,real):
    if real:return pack((0.,-.5,1.,1.25,-.125,.25,.75,-0.)[(i+c.seed)%8])
    return (0,1,2,5,0xffffffff,0x80000000,0x7fffffff)[(i+c.seed)%7]
def modify(c,m,p,t,i):
    if c.mutate and t==VECTOR:put(m,p+44,pack(i+.25))
    if c.mutate and t==EVENT:
        put(m,p+8,pack(i+8));put(m,p+24,pack(i-2));m[p+60]=255-i
        put(m,p+28,35+i,2);put(m,p+62,65533-i,2)
def velocity(a,b,s):
    return add(s,pack(half(a)/64)),add(s,pack(half(b)/32)),add(s,pack((half(a)+half(b))/128))
def expect(m0,c,p,home,argv):
    m=dict(m0);calls=[];counts={RNG:0,REAL:0,VECTOR:0,EVENT:0}
    def call(t,args=()):
        i=counts[t];counts[t]+=1
        if t==EVENT and c.limit and i==c.limit:raise StopLoop
        calls.append((t,args))
        if t in(RNG,REAL):
            if not c.real:return bounded(c,i,t==REAL)
            v=step(m)
            return v if t==RNG else mul(pack(v&65535),read(m,FACTOR))
        modify(c,m,p,t,i)
    def field(k):return read(m,p+k)
    def draw(r,k):
        base=half(read(m,p+k,2));span=U(half(read(m,p+k+2,2))+1)
        if not span:raise SpanBreak
        return U(base+r%span)
    width=add(field(44),field(44))
    why='return'
    try:
        n=call(RNG);span=U(1+field(4))
        if not span:raise SpanBreak
        remaining=U(n%span+field(0))
        while remaining:
            rot=tuple(mul(call(REAL),pack(360)) for _ in range(3))
            a,b,s=call(RNG),call(RNG),call(REAL)
            a=U(half(draw(a,28)));b=U(half(draw(b,32)));s=add(mul(s,field(40)),field(36))
            call(VECTOR,(a,b,s,home-44))
            vel=velocity(a,b,s)
            def jitter():return add(mul(call(REAL),width),field(44)^0x80000000)
            accel=(jitter(),0,jitter())
            x,y,d=call(REAL),call(REAL),call(RNG)
            args=(p+8,home-32,add(mul(x,field(24)),field(20)),home-44,home-12,add(mul(y,field(52)),field(48)),field(56),m[p+60],draw(d,62),argv[1]&255,0,argv[2]&255,argv[3])
            call(EVENT,(args,vector(m,p+8),rot,vel,accel))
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
        self.c=c;self.provider_returns=set();self.effect_counts={t:0 for t in(RNG,REAL,VECTOR,EVENT)}
        linked=dict(PROGRAMS)if c.real else {}
        entry,code=CALLERS.get(c.caller,(ENTRY,w))
        if c.caller:linked.update(zip(range(ENTRY,ENTRY+620,4),w))
        args={0:(INPUT,c.alt,c.mode,c.param),1:(ACTOR,0x123456fe,0),2:(POS,)}[c.caller]
        super().__init__(code,fixture(c),c,entry=entry,s=SYMBOLS,arguments=args,connected=linked)
        self.code=ProviderCode(self.code,self);self.home=STACK+c.phase;self.arg=args;self.start=None;self.target_calls=[]
        self.reason='return'
        if not c.caller:self.start=dict(self.memory)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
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
        a=tuple(map(U,self.arguments({ENTRY:4,RNG:0,REAL:0,VECTOR:4,EVENT:13,PICK:4,EMIT:4}[t])))
        if t==ENTRY:
            self.start=dict(self.memory);self.home=self.r[29];self.arg=a
            expected=(self.home+(24 if self.c.caller==1 else 132),self.c.caller-1,255,1)
            assert a==expected,(a,expected)
        if t in self.effect_counts:
            i=self.effect_counts[t]
            if t==EVENT and self.c.limit and i==self.c.limit:raise StopLoop
            self.effect_counts[t]+=1
            if self.c.real and t in(RNG,REAL):self.provider_returns.add(self.r[31])
            if t==EVENT:self.target_calls.append((t,(a,*(vector(self.memory,a[i])for i in(0,1,3,4)))))
            else:self.target_calls.append((t,a))
        self.calls.append((t,a))
    def hook(self,t):
        a=self.calls[-1][1];i=self.effect_counts.get(t,1)-1
        if t==PICK:
            assert a[1:]==(ACTOR,0,254)
            for k,v in enumerate(vector(self.memory,POS)):put(self.memory,a[0]+4*k,v)
        if t==EMIT:assert a[1:]==(255,255,1)
        if t==VECTOR:
            for k,v in enumerate(velocity(*a[:3])):put(self.memory,a[3]+4*k,v)
        modify(self.c,self.memory,self.arg[0],t,i)
        for k in range(4):self.put(self.r[29]+4*k,0xb5000000+k,4)
        for k in(1,2,3,*range(4,16),24,25):self.r[k]=0xd5000000+k
        self.f[:20]=[0xa5000000+k for k in range(20)]
        if t==RNG:self.r[2]=bounded(self.c,i,False)
        if t==REAL:self.f[0]=bounded(self.c,i,True)
        self.hi,self.lo,self.condition=0x1010,0x2020,True
    def check(self):
        try:self.run()
        except SpanBreak:self.reason='break'
        except StopLoop:self.reason='prefix'
        c=self.c
        if c.skip:assert not self.calls and self.start is None;return self
        assert self.start
        if c.caller:
            p=self.arg[0]
            assert [read(self.start,p+i)for i in(0,4)]==([5,22]if c.caller==1 else[24,10])
            assert vector(self.start,p+8)==vector(self.start,POS)
            assert sum(t==ENTRY for t,_ in self.calls)==1
            assert self.calls[-1][0]==(EVENT if c.caller==1 else EMIT)
        calls,reason,m=expect(self.start,c,self.arg[0],self.home,self.arg)
        assert self.reason==reason,(c,self.reason,reason)
        assert self.target_calls==calls,(c,next(((a,b)for a,b in zip(self.target_calls,calls)if a!=b),(len(calls),len(self.target_calls))))
        assert all(self.memory[p]==v for p,v in m.items()if not STACK+c.phase-640<=p<STACK+c.phase+16)
        return self
def state(m):return m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.target_calls,m.memory,m.trace,m.current_pc,m.delay_of,m.reason
def cases():
    for phase,seed,real in itertools.product((0,8),range(7),(0,1)):
        c=Case(phase=phase,seed=seed,real=real)
        for v in (c,replace(c,mutate=1),replace(c,count=0),replace(c,count=1,span=3),replace(c,first=0,second=0,duration=0,alt=0,mode=256),replace(c,first=-2,second=32767,duration=32767,base=32767),replace(c,caller=1,skip=1),replace(c,caller=1),replace(c,caller=2)):yield v
    for phase in (0,8):
        for key in('span','first','second','duration'):yield Case(phase=phase,**{key:-1})
        yield Case(phase=phase,count=-1,limit=2)
def main():
    dest=O/'guest-v33.json';assert not dest.exists()
    programs=streams();seen=set();cuts=0;vec=list(cases())
    for c in vec:
        machines=[Machine(w,c).check() for w in programs]
        assert state(machines[0])==state(machines[1])==state(machines[2])
        seen.update(machines[0].visits)
    assert set(range(ENTRY,ENTRY+620,4))<=seen and set(PROGRAMS)<=seen
    for phase in (0,8):
        for c in (Case(phase=phase,count=0),Case(phase=phase,count=1,mutate=1),Case(phase=phase,second=-1)):
            for cut in range(Machine(programs[0],c).check().all_accesses):
                partial=[]
                for w in programs:
                    m=Machine(w,c);m.cut=cut
                    try:m.run()
                    except AccessBoundary:partial.append(state(m))
                    else:raise AssertionError(cut)
                assert partial[0]==partial[1]==partial[2];cuts+=1
    row=dict(passed=True,cases=len(vec),executions=len(vec)*3,caller_cases=sum(c.caller>0 for c in vec),actual_RNG_cases=sum(c.real and not c.skip for c in vec),visited=155,cuts=cuts,cut_executions=cuts*3,software_breaks=8,bounded_negative_count_prefixes=2,angle_and_factory_bounded=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
