"""Compare the original and both object forms, including two original caller setup blocks."""
from tools.tests.game_surface_effect_emitter_15150d1c_match_qualify import *
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating
RNG,REAL,VECTOR,TRACE,ZONE,EVENT=0x150ada20,0x150ada68,0x15143794,0x150ac9c0,0x15145c90,0x151d9b8c
POS,INPUT,TABLE=0x80000,0xa0000,0xb0000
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
    return (original('target'),tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)))
def providers():
    rom=(C/'conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    out={};literals={};blocks={}
    for va,n in [(RNG,72),(REAL,100),(ZONE,64),(FACTOR,4),(0x800a4630,4),(0x800ab04c,4),(0x15136c3c,788),(0x151cfa4c,1496),(TRACE,2468),(VECTOR,160),(EVENT,804)]:
        pos=va-0x15000000+0x2d4b0 if va<0x80000000 else va-0x80089320+0x22dde0
        raw=rom[pos:pos+n];base=elf_slot_offset(elf,va,n)
        if va==0x15136c3c:
            import re
            listing=(B/'conker/asm/nonmatchings/game_161520/func_15136C3C.s').read_text()
            assert raw==bytes.fromhex(''.join(re.findall(r'/\* [0-9A-F]+ [0-9A-F]+ ([0-9A-F]{8}) \*/',listing)))
            assert raw!=elf[base:base+n]
        elif va in (0x151cfa4c,TRACE):
            assert raw==(O/('original-'+('caller'if va==0x151cfa4c else'trace')+'.bin')).read_bytes()
            assert raw!=elf[base:base+n]
        else:assert raw==elf[base:base+n],hex(va)
        if va in(0x15136c3c,0x151cfa4c,TRACE):
            import re
            addrs=[int(x,16)for x in re.findall('glabel func_([0-9A-F]+)',(O/'original-trace.s').read_text())]if va==TRACE else[va]
            assert len(addrs)==(9 if va==TRACE else 1)
            stub=bytearray(n)
            for x in addrs:stub[x-va:x-va+8]=bytes.fromhex('0000102503e00008')
            assert elf[base:base+n]==stub,hex(va)
        if va in(RNG,REAL,ZONE):out.update(zip(range(va,va+n,4),sample(raw)))
        elif va>=0x80000000:literals.update({va+i:b for i,b in enumerate(raw)})
        elif va in(0x15136c3c,0x151cfa4c):
            which,start,end=(1,0x15136d84,0x15136e4c)if va==0x15136c3c else(2,0x151cfee0,0x151cff74)
            block=sample(raw[start-va:end-va+4])
            assert block[-3]==0x0d454347
            blocks[which]=(start,block,end)
    return out,literals,blocks
PROGRAMS,LITERALS,CALLERS=providers()
class SpanBreak(Exception):pass
class StopLoop(Exception):pass
class SliceReturn(Exception):pass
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
    channel:int=0xabcdef01
    param:int=0x87654321
    mutate:int=0
    branch:int=0
    limit:int=0
def fixture(c):
    sp=STACK+c.phase
    m={sp+i:(i*17+c.seed*29+71)&255 for i in range(-640,640)}
    m.update(LITERALS);put(m,SEED,U(0xa23456fe+c.seed));put(m,SEED+4,U(0x67432109-c.seed))
    put(m,0x800dbef4,TABLE)
    for j in range(2):
        for k in range(160):m[TABLE+j*160+k]=j*128+k
    for n in (0xd0,0x24c):put(m,sp+n,c.channel);put(m,sp+n+4,c.param)
    for i in range(48):m[INPUT+i]=(i*41+c.seed)&255
    put(m,INPUT,U(c.count));put(m,INPUT+4,U(c.span))
    for off,val in [(8,1.25),(12,-2.5),(16,3.75),(28,17.5),(32,20),(36,-2.25)]:
        put(m,INPUT+off,pack(val))
        if off<20:put(m,POS+off-8,pack(val));put(m,sp+0xac+off-8,pack(val))
    for off,val in [(20,-32766+c.seed),(22,c.first),(24,-50),(26,c.second),(40,c.base),(42,c.duration)]:put(m,INPUT+off,val&65535,2)
    m[INPUT+44]=(3+c.seed*17)&255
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
    if c.mutate and t==VECTOR:put(m,p+8,pack(i+0.25))
    if c.mutate and t==TRACE:put(m,p+32,pack(i-2));m[p+44]=255-i
    if c.mutate and t==EVENT:put(m,p+20,35+i,2);put(m,p+40,65533-i,2)
def surface(c,i,limit):
    path=(i+c.seed)%6 if c.branch==6 else c.branch
    zone=[-1,-1,0,1,1,1][path]
    metric=[pack(0),pack(0),pack(0),limit,pack(floating(limit)+1),pack(-1)][path]
    return (int(path!=1),U(zone),metric,tuple(pack(k+i+.5) for k in range(3)),tuple((k*8123-i)&65535 for k in range(9)))
def velocity(a,b,s):
    return add(s,pack(half(a)/64)),add(s,pack(half(b)/32)),add(s,pack((half(a)+half(b))/128))
def expect(m0,c,p,home,argv):
    m=dict(m0);calls=[];counts={t:0 for t in(RNG,REAL,VECTOR,TRACE,ZONE,EVENT)}
    def call(t,args=()):
        i=counts[t];counts[t]+=1
        if t==VECTOR and c.limit and i==c.limit:raise StopLoop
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
    why='return'
    try:
        n=call(RNG);span=U(1+field(4))
        if not span:raise SpanBreak
        remaining=U(n%span+field(0))
        while remaining:
            a,b=call(RNG),call(RNG)
            a=U(half(draw(a,20)));b=U(half(draw(b,24)));s=pack(100)
            call(VECTOR,(a,b,s,home-16))
            vel=velocity(a,b,s)
            hit,zone,metric,xyz,tri=surface(c,counts[TRACE],field(28))
            call(TRACE,(*vector(m,p+8),*vel,0,home-36,home-48,home-44,home-40,home-52,home-56,0,0))
            if hit:
                call(ZONE,(zone,))
                if zone!=0 and floating(metric)<floating(field(28)):
                    x,y,d=call(REAL),call(RNG),call(RNG)
                    args=(m[p+44],add(mul(x,field(36)),field(32)),100+y%156,home-36,home-48,draw(d,40),1,1,1,argv[1]&255,argv[2])
                    call(EVENT,(args,tri,xyz))
            remaining-=1
    except SpanBreak:why='break'
    except StopLoop:why='prefix'
    return calls,why,m
# The 64-bit RNG subset follows the angular request emitter oracle.
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if pc==self.owner.end:
            assert self.owner.saved==tuple(self.owner.r[k]for k in (*range(16,24),28,29,30))
            assert self.owner.saved_f==tuple(self.owner.f[20:]) and self.owner.r[31]==pc
            raise SliceReturn
        if pc in self.owner.provider_returns:
            self.owner.provider_returns.remove(pc)
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.r[r])
        return super().__getitem__(pc)
class Machine(FactoryOracle):
    def __init__(self,w,c):
        self.c=c;self.provider_returns=set();self.effect_counts={t:0 for t in(RNG,REAL,VECTOR,TRACE,ZONE,EVENT)}
        linked={a:v for a,v in PROGRAMS.items()if c.real or ZONE<=a<ZONE+64}
        entry,code,self.end=CALLERS.get(c.caller,(ENTRY,w,None))
        if c.caller:linked.update(zip(range(ENTRY,ENTRY+628,4),w))
        args=(INPUT,c.channel,c.param)
        super().__init__(code,fixture(c),c,entry=entry,s=SYMBOLS,arguments=args,connected=linked)
        self.code=ProviderCode(self.code,self);self.home=STACK+c.phase;self.arg=args;self.start=None;self.target_calls=[]
        self.reason='return'
        if c.caller==1:self.r[8]=[0x800a3ff8,0x800a40c8,0x800a40f8,0x800a4000][c.seed%4]
        if c.caller==2:self.r[16]=POS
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
        a=tuple(map(U,self.arguments({ENTRY:3,RNG:0,REAL:0,VECTOR:4,TRACE:15,ZONE:1,EVENT:11}[t])))
        if t==TRACE:a=(self.f[12],self.f[14],*a[2:])
        if t==ENTRY:
            self.start=dict(self.memory);self.home=self.r[29];self.arg=a
            self.saved=tuple(self.r[k]for k in (*range(16,24),28,29,30));self.saved_f=tuple(self.f[20:])
            expected=(self.home+(72 if self.c.caller==1 else 196),self.c.channel&255,self.c.param)
            assert a==expected,(a,expected)
        if t in self.effect_counts:
            i=self.effect_counts[t]
            if t==VECTOR and self.c.limit and i==self.c.limit:raise StopLoop
            self.effect_counts[t]+=1
            if self.c.real and t in(RNG,REAL):self.provider_returns.add(self.r[31])
            if t==EVENT:self.target_calls.append((t,(a,tuple(read(self.memory,a[3]+2*j,2) for j in range(9)),vector(self.memory,a[4]))))
            else:self.target_calls.append((t,a))
        self.calls.append((t,a))
    def hook(self,t):
        a=self.calls[-1][1];i=self.effect_counts[t]-1
        if t==VECTOR:
            for k,v in enumerate(velocity(*a[:3])):put(self.memory,a[3]+4*k,v)
        if t==TRACE:
            hit,zone,metric,xyz,tri=surface(self.c,i,read(self.memory,self.arg[0]+28))
            for j,v in enumerate(tri):put(self.memory,a[7]+2*j,v,2)
            for addr,v in zip(a[8:13],(*xyz,metric,zone)):put(self.memory,addr,v)
        modify(self.c,self.memory,self.arg[0],t,i)
        for k in range(4):self.put(self.r[29]+4*k,0xb5000000+k,4)
        for k in(1,2,3,*range(4,16),24,25):self.r[k]=0xd5000000+k
        self.f[:20]=[0xa5000000+k for k in range(20)]
        if t==TRACE:self.r[2]=hit
        if t==RNG:self.r[2]=bounded(self.c,i,False)
        if t==REAL:self.f[0]=bounded(self.c,i,True)
        self.hi,self.lo,self.condition=0x1010,0x2020,True
    def check(self):
        try:self.run()
        except SliceReturn:assert self.c.caller
        except SpanBreak:self.reason='break'
        except StopLoop:self.reason='prefix'
        c=self.c
        assert self.start
        if c.caller:
            p=self.arg[0]
            assert [read(self.start,p+i)for i in(0,4)]==([12,3]if c.caller==1 else[15,6])
            assert vector(self.start,p+8)==vector(self.start,POS)
            assert self.start[p+44]==(int(c.seed%4!=3)if c.caller==1 else 2)
            assert sum(t==ENTRY for t,_ in self.calls)==1
        calls,reason,m=expect(self.start,c,self.arg[0],self.home,self.arg)
        assert self.reason==reason,(c,self.reason,reason)
        assert self.target_calls==calls,(c,next(((a,b)for a,b in zip(self.target_calls,calls)if a!=b),(len(calls),len(self.target_calls))))
        assert all(self.memory[p]==v for p,v in m.items()if not STACK+c.phase-640<=p<STACK+c.phase+16)
        return self
def state(m):return m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.target_calls,m.memory,m.trace,m.current_pc,m.delay_of,m.reason
def cases():
    for phase,seed,real in itertools.product((0,8),range(4),(0,1)):
        c=Case(phase=phase,seed=seed,real=real)
        for j in range(7):yield replace(c,branch=j)
        for v in (replace(c,mutate=1),replace(c,count=0),replace(c,count=1,span=3),replace(c,first=0,second=0,duration=0,channel=0),replace(c,first=-2,second=32767,duration=32767,base=32767),replace(c,caller=1,branch=6),replace(c,caller=2,branch=6)):yield v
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
    assert set(range(ENTRY,ENTRY+628,4))<=seen and set(PROGRAMS)<=seen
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
    row=dict(passed=True,cases=len(vec),executions=len(vec)*3,caller_cases=sum(c.caller>0 for c in vec),actual_RNG_cases=sum(c.real for c in vec),visited=157,cuts=cuts,cut_executions=cuts*3,software_breaks=8,bounded_negative_count_prefixes=2,real_zone_code=True,caller_setup_blocks_only=True,direction_trace_and_factory_bounded=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
