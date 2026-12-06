"""Independent sequential-emitter contract; raw multiply comparisons are finite-only."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_sequential_trail_emitter_151072bc_match as p;from tools.tests import game_sequential_trail_emitter_151072bc_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;U=lambda n:n&0xffffffff;S16=lambda n:((n&65535)^32768)-32768
OWNER,RECORD,EXTRA,ALT_EXTRA,POINTS,ALT_POINTS,MARK=0x200000,0x210000,0x220000,0x230000,0x240000,0x250000,0x260000
FLOAT,INTEGER,DIRECTION,ALLOC,COPY=tuple(p.SYMBOLS[n]for n in('func_150ADA68','func_150ADA20','func_15143794','func_15105CE0','memcpy'))
ARITY={FLOAT:0,INTEGER:0,DIRECTION:4,ALLOC:4,COPY:3};PACKET_UNWRITTEN=(3,53,54,55,77,78,79)
FLOAT_SLOTS={1:0,4:1,8:2};INTEGER_SLOTS={2:0,3:1,6:2,7:3,10:4,11:5,12:6}
@dataclass(frozen=True)
class Case:
    active:bool=False;count:int=5;index:int=1;allocated:bool=True;seed:int=0;phase:int=0;mutation:int=0;rm:int=0;entry_csr:object=None
    floats:tuple=(0x3e000000,0x3ec00000,0x3f600000)
    integers:tuple=(0x80000000,0xffffffff,0x87654321,0x12345678,0xfedcba98,0x7fffffff,0xabcd1234)
    directions:tuple=(0x3e800000,0xbf000000,0x3f800000,0x40000000,0,0xbf800000)

def home(c):return STACK+c.phase
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return(initial_csr(c)&0x800000)|((c.rm+n)&3)|((n&31)<<2)
def data(m,a,n):return bytes(m[a+j]for j in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+512}
def args(c):return(OWNER,)

def fixture(c):
    m={home(c)+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)}
    regions=((OWNER-16,144),(RECORD-16,192),(EXTRA-16,64),(ALT_EXTRA-16,64),(POINTS-16,128),(ALT_POINTS-16,128),(MARK,32))
    assert all(a+n<=home(c)-2048 or a>=home(c)+512 for a,n in regions)
    assert all(a+n<=b or b+k<=a for i,(a,n)in enumerate(regions)for b,k in regions[i+1:])
    for a,n in regions:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    m[OWNER+1]=(c.seed*3+7)&255;m[OWNER+12]=(c.seed*5+11)&255;m[OWNER+13]=c.seed&254;put(m,OWNER+14,30,2)
    put(m,OWNER+40,c.count);put(m,OWNER+44,c.index);put(m,OWNER+48,RECORD if c.active else 0);put(m,OWNER+52,POINTS)
    for off,value in((0,10.),(4,3.),(8,20.),(12,1.),(16,4.)):put(m,OWNER+56+off,fp.bits(value))
    for off,value in((20,63),(22,-2),(24,17),(26,4),(28,7)):put(m,OWNER+56+off,value,2)
    put(m,OWNER+88,3);put(m,OWNER+92,5)
    for j,v in enumerate((120,180,220,100,50)):m[OWNER+96+j]=v
    for base in(POINTS,ALT_POINTS):
        for j in range(24):put(m,base+j*4,fp.bits((j-11)/4+(base==ALT_POINTS)*10))
    put(m,RECORD+96,EXTRA);put(m,MARK,0);return m

def exposed(t,a):
    if t in(FLOAT,INTEGER):return()
    if t==DIRECTION:return((a[3],12),)
    if t==ALLOC:return((a[0],80),)
    assert t==COPY;return((a[1],a[2]),)
def observation(m,c,t,a,csr):return public(m,c),tuple(data(m,x,n)for x,n in exposed(t,a)),csr

def effect(m,c,t,a,n):
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:
        m[OWNER+1]=(n*3+c.seed)&255;m[OWNER+12]=(n*5+c.seed)&255
        for j in range(5):m[OWNER+96+j]=(n*7+j*11+c.seed)&255
        put(m,OWNER+82,n-9,2);put(m,OWNER+84,3+n%7,2)
    if c.mutation&2:put(m,RECORD+96,ALT_EXTRA)
    if c.mutation&8:put(m,OWNER+44,n%4)
    if c.mutation&16:
        put(m,OWNER+52,ALT_POINTS if n&1 else POINTS)
        for j in range(5):put(m,OWNER+56+4*j,fp.bits((n+j+1)/4))
    if c.mutation&32:put(m,OWNER+40,n%3)
    if t==FLOAT:assert n in FLOAT_SLOTS;return c.floats[FLOAT_SLOTS[n]]
    if t==INTEGER:assert n in INTEGER_SLOTS;return c.integers[INTEGER_SLOTS[n]]
    if t==DIRECTION:
        assert n in(5,9);k=0 if n==5 else 3
        for j in range(3):put(m,a[3]+4*j,c.directions[k+j])
    elif t==ALLOC:
        for j,v in enumerate(data(m,a[0],80)):m[RECORD+16+j]=v
        if c.mutation&4:
            for j in range(80):m[a[0]+j]=(n*13+j*7)&255
        return RECORD if c.allocated else 0
    else:
        assert t==COPY and a[2]==4;blob=data(m,a[1],4)
        for j,v in enumerate(blob):m[a[0]+j]=v
        return a[0]
    return 0xb1000000+n

def reference(initial,c,h=None):
    h=home(c)if h is None else h;frame=h-168;m=dict(initial);calls=[];obs=[];events=[];csr=initial_csr(c)
    def call(t,a=()):
        nonlocal csr
        a=tuple(map(U,a));calls.append((t,a));obs.append(observation(m,c,t,a,csr));v=effect(m,c,t,a,len(calls));csr=provider_csr(c,len(calls));return v
    def op(fn,a,b):
        nonlocal csr
        events.append((fn,a,b,csr&3));v,csr=fp.calc(fn,a,b,csr);return v
    if read(m,OWNER+48):return m,calls,obs,events,csr
    count=U(read(m,OWNER+40)-1);index=read(m,OWNER+44)
    signed=lambda n:(n^0x80000000)-0x80000000
    if signed(index)>=signed(count):put(m,OWNER+14,-1,2);m[OWNER+13]|=1;return m,calls,obs,events,csr
    put(m,frame+80,OWNER);m[frame+86]=1;m[frame+136]=255
    sample=call(FLOAT);v=op(2,sample,read(m,OWNER+60));put(m,frame+148,op(0,v,read(m,OWNER+56)))
    put(m,frame+144,read(m,OWNER+64));put(m,frame+152,read(m,OWNER+78,2),2);put(m,frame+154,read(m,OWNER+80,2),2)
    for dst,offset in((frame+88,0),(frame+124,12)):
        source=U(read(m,OWNER+52)+read(m,OWNER+44)*12+offset)
        for j in range(12):m[dst+j]=m[source+j]
    for k in range(2):
        first,second=call(INTEGER),call(INTEGER);sample=call(FLOAT);angle=S16(read(m,OWNER+76,2));divisor=U(angle+1);assert divisor
        pitch=S16(U(second%divisor-(angle>>1)-64));v=op(2,sample,read(m,OWNER+72));radius=op(0,v,read(m,OWNER+68))
        call(DIRECTION,(first&255,pitch,radius,frame+68));source=frame+(88 if k==0 else 124);dest=frame+(100 if k==0 else 112)
        for j in range(3):put(m,dest+4*j,op(0,read(m,source+4*j),read(m,frame+68+4*j)))
    for j in range(3):m[frame+156+j]=m[OWNER+96+j]
    random=call(INTEGER);divisor=U(S16(read(m,OWNER+84,2))+1);assert divisor;put(m,frame+84,random%divisor+S16(read(m,OWNER+82,2)),2)
    random=call(INTEGER);divisor=m[OWNER+100]+1;m[frame+159]=(random%divisor+m[OWNER+99])&255;m[frame+160]=1
    random=call(INTEGER);divisor=U(read(m,OWNER+92)+1);assert divisor;put(m,frame+140,random%divisor+read(m,OWNER+88))
    value=call(ALLOC,(frame+84,4,m[OWNER+12],m[OWNER+1]));put(m,OWNER+48,value)
    if value:call(COPY,(read(m,value+96),frame+80,4))
    put(m,OWNER+44,read(m,OWNER+44)+1)
    return m,calls,obs,events,csr

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=args(c)if arguments is None else arguments,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.observations=[];self.fp_events=[];self.initial=dict(self.memory);self.before_f=self.f[:];self.provider_count=0
    def execute(self,w):
        fmt,ft,fs,fd,fn=w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if w>>26==17 and fmt==16 and fn in(0,2):
            a,b=self.f[fs],self.f[ft];left,right=(b,a)if self.raw and self.current_pc in(ENTRY+296,ENTRY+464)else(a,b)
            self.fp_events.append((fn,left,right,self.fcsr&3));self.f[fd],self.fcsr=fp.calc(fn,a,b,self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observation(self.memory,self.c,t,a,self.fcsr));self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=U(0xb1000000+self.provider_count if t==FLOAT else value)
        if t==FLOAT:self.f[0]=value
        self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,events,csr=reference(self.initial,self.c)
        assert self.calls==calls and self.observations==obs,(self.c,'calls/observations')
        assert public(self.memory,self.c)==public(m,self.c)and self.fp_events==events and self.fcsr==csr,(self.c,'public/FP')
        assert self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:]

def streams():
    result=[struct.unpack('>210I',(p.O/'original-target.bin').read_bytes())]
    for n in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/n,p.FN);result.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(result)
def corpus():
    for i in range(512):
        yield Case(active=i%7==0,count=(0,1,2,5)[i%4],index=(0,1,2,3)[i//4%4],allocated=i%5!=0,seed=i&255,phase=(i&1)*8,mutation=(i//3)%64,rm=(i//7)%4,integers=tuple(U((i+j)*0x87654321)for j in range(7)),floats=tuple(fp.bits(((i+j)%33)/32)for j in range(3)))
    for count,index,phase,rm in itertools.product((-1,0,1,2,5),(-1,0,1,4), (0,8),range(4)):
        # Keep point dereferences valid when the signed gate admits a negative index.
        if index<0 and count>0:continue
        yield Case(count=count,index=index,phase=phase,rm=rm)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0;outcomes=set();padding=set()
    for c in corpus():
        machines=[]
        for side,w in enumerate(programs):q=Machine(w,c,raw=side==1).run();q.verify();machines.append(q);seen[side]|={pc for pc in q.visits if ENTRY<=pc<ENTRY+840}
        a,b,n=machines
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.condition,n.trace,n.calls)
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace,a.calls,a.observations,a.fp_events)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.trace,b.calls,b.observations,b.fp_events)
        for(t,_),obs in zip(a.calls,a.observations):
            if t==ALLOC:padding.add(tuple(obs[1][0][j]for j in PACKET_UNWRITTEN))
        outcomes.add(len(a.calls));count+=1
    assert seen[0]==seen[1]==seen[2]and outcomes=={0,13,14}and len(padding)>1
    dead=sorted((pc-ENTRY)//4 for pc in set(range(ENTRY,ENTRY+840,4))-seen[0])
    row=dict(cases=count,executions=count*3,reachable_words=len(seen[0]),unreached_words=dead,active_exhausted_failed_and_successful_routes=True,full_80_packet_4_extra_bytes=True,arbitrary_unwritten_packet_variants=len(padding),all_four_rounding_modes=True,two_stack_phases=True,seven_unsigned_integer_draws_and_three_float_draws=True,opaque_parameter_point_pointer_index_and_extra_mutations=True,normalized_all_memory_registers_FP_status_and_accesses_literal_equal=True,raw_two_multiply_commutativity_only_finite_domain=True,raw_NaN_payload_and_hardware_traps_not_claimed=True,independent_semantic_contract=True,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
