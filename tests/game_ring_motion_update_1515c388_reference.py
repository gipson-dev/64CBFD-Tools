"""Original, raw and projected ring updater against an independent bit model.

Masked SSE is a concrete binary32 test primitive, not an R4300 NaN/trap model.
The raw observer is the two-pointer ABI, public memory, all physical accesses,
ordered FP operations and saved state. Unpassed volatile GPRs are not observed.
"""
from dataclasses import dataclass
from pathlib import Path
from tools.experiments import game_ring_motion_update_1515c388_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_ring_motion_update_1515c388_programs import streams, ENTRY, TABLE, DT, SYMBOLS
from tools.tests import game_ring_motion_update_1515c388_fp32 as fp32
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=lambda x:x&0xffffffff
s8=lambda x:((x&255)^128)-128
bits=fp32.bits
ACTOR=0x30000;POINTS=(0x50000,0x52000);PARAMS=(0x60000,0x61000);MARK=0x70000
APPEND=0x1515cf9c;REMOVE=0x1515d030;OPAQUE=0x1515ffff
assert all(not STACK-4096<=p<STACK+4096 for p in(ACTOR,*POINTS,*PARAMS,MARK))
REGIONS=((ACTOR,0x9c),)+tuple((p,16*128)for p in POINTS)+tuple((p,0x3c)for p in PARAMS)+((DT,4),(MARK,4))
@dataclass(frozen=True)
class Case:
    capacity:int=4;tail:int=0;head:int=3;count:int=3;callback:int=-1;result:int=1;effects:int=0;pattern:int=0;fcsr:int=0;phase:int=0;seed:int=0;connected:bool=False

def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-1024,256)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    m[ACTOR+0x25]=c.capacity;m[ACTOR+0x2c]=c.count&255;m[ACTOR+0x2d]=c.tail&255;m[ACTOR+0x2e]=c.head&255
    put(m,ACTOR+0x94,POINTS[0]);put(m,ACTOR+0x98,PARAMS[0])
    vals=(bits(1.),bits(-.25),bits(.1),0,0x80000000,1,0x80000001,0x007fffff,0x00800000,0x7f7fffff)
    for j,p in enumerate(POINTS):
        for i in range(128*4):put(m,p+4*i,vals[(c.pattern+i+j)%len(vals)])
    for j,p in enumerate(PARAMS):
        for i in range(1,5):put(m,p+4*i,vals[(c.pattern+i+j)%len(vals)])
        m[p+0x38]=c.callback&255
    for i in range(3):put(m,ACTOR+0x10+4*i,bits(float(i+1)))
    put(m,DT,bits(.125)if c.pattern<5 else vals[c.pattern%len(vals)]);put(m,MARK,0)
    for i,t in enumerate((0,APPEND if c.connected else OPAQUE,REMOVE if c.connected else OPAQUE,0)):put(m,TABLE+4*i,t)
    return m

def public(m):return{p:m[p]for a,n in REGIONS for p in range(a,a+n)}
def canonical(m):return bytes(m[p+i]for p,n in REGIONS for i in range(n))
def effect(m,c):
    if c.effects&1:m[ACTOR+0x2c]=1;m[ACTOR+0x2d]=(c.tail+1)%c.capacity
    if c.effects&2:put(m,ACTOR+0x94,POINTS[1]);put(m,ACTOR+0x98,PARAMS[1])
    if c.effects&4:
        put(m,POINTS[0]+16*s8(m[ACTOR+0x2d]),bits(23.));put(m,PARAMS[0]+4,bits(-9.));put(m,DT,bits(.5))
    put(m,MARK,c.result)
def callback(m,c):
    if not c.connected:effect(m,c);return U(c.result)
    if c.callback==1:
        count=s8(m[ACTOR+0x2c]);cap=m[ACTOR+0x25]
        if count<cap-1:
            base=read(m,ACTOR+0x94);head=s8(m[ACTOR+0x2e]);m[ACTOR+0x2c]=(count+1)&255
            for i in range(3):put(m,base+16*head+4*i,read(m,ACTOR+0x10+4*i))
            put(m,base+16*head+12,read(m,PARAMS[0]+8));m[ACTOR+0x2e]=(head+1)&255
            if s8(m[ACTOR+0x2e])==cap:m[ACTOR+0x2e]=0
        else:m[PARAMS[0]+0x39]=255
        return 1
    assert c.callback==2
    count=s8(m[ACTOR+0x2c])
    if count<3:return 0
    m[ACTOR+0x2c]=(count-1)&255;m[ACTOR+0x2e]=(s8(m[ACTOR+0x2e])-1)&255
    if s8(m[ACTOR+0x2e])<0:m[ACTOR+0x2e]=(m[ACTOR+0x25]-1)&255
    return 1

def reference(initial,c):
    m=dict(initial);csr=c.fcsr;ops=[];calls=[];points=read(m,ACTOR+0x94);params=read(m,ACTOR+0x98)
    def calc(fn,a,b):
        nonlocal csr
        ops.append((fn,a,b));v,flags=fp32.operation(a,b,fn,csr&3);csr=fp32.update_fcsr(csr,flags);return v
    iterations=0
    if s8(m[ACTOR+0x2c])!=0:
        index=s8(m[ACTOR+0x2d])
        while index!=s8(m[ACTOR+0x2e]):
            iterations+=1;assert iterations<=128,('outside finite valid ring',c)
            p=points+16*index;vy=read(m,p+12)
            dx=calc(2,read(m,params+4),read(m,DT));put(m,p,calc(0,read(m,p),dx))
            dt=read(m,DT);dy=calc(2,vy,dt);accel=calc(2,read(m,params+16),dt);accel=calc(2,accel,dt);accel=calc(2,accel,bits(.5));dy=calc(0,dy,accel);put(m,p+4,calc(0,read(m,p+4),dy))
            dz=calc(2,read(m,params+12),read(m,DT));put(m,p+8,calc(0,read(m,p+8),dz))
            dv=calc(2,read(m,params+16),read(m,DT));put(m,p+12,calc(0,vy,dv))
            index+=1
            if index==m[ACTOR+0x25]:index=0
    rejected=False
    if s8(m[params+0x38])!=-1:
        t=read(m,TABLE+4*s8(m[params+0x38]));calls.append((t,(ACTOR,params)));rejected=callback(m,c)==0
    if s8(m[ACTOR+0x2c])>0:
        for i in range(3):put(m,ACTOR+0x54+4*i,read(m,points+16*s8(m[ACTOR+0x2d])+4*i))
    else:
        for i in range(3):put(m,ACTOR+0x54+4*i,0)
    return dict(public=public(m),ops=ops,fcsr=csr,result=int(not rejected),calls=calls,iterations=iterations)

class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.fp=[];code={}if connected is None else dict(connected)
        if c.connected:
            for p,n in((APPEND,40),(REMOVE,22)):code.update(zip(range(p,p+4*n,4),struct.unpack('>%dI'%n,(O/('func_%08X-original.bin'%p)).read_bytes())))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(ACTOR,)if arguments is None else arguments,connected=code)
        self.fcsr=c.fcsr;self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,2):
            a,b=self.f[fs],self.f[ft];v,flags=fp32.operation(a,b,fn,self.fcsr&3);self.fcsr=fp32.update_fcsr(self.fcsr,flags);self.f[fd]=v;self.fp.append((fn,a,b));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in(APPEND,REMOVE,OPAQUE),hex(t);a=tuple(self.arguments(2));assert a==(ACTOR,PARAMS[0]),a;self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t==OPAQUE and not self.c.connected;v=callback(self.memory,self.c)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0x3f000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=v

def abi(m):return(tuple(m.r[i]for i in(2,*range(16,24),26,27,28,29,30,31)),m.f,m.fcsr,m.hi,m.lo,m.calls,m.fp)
def literal(m):return(m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.fp,m.trace)
def check(words,c):
    m=Oracle(words,c).run();q=reference(m.initial,c)
    actual=(public(m.memory),m.fp,m.fcsr,m.r[2],m.calls);wanted=tuple(q[n]for n in('public','ops','fcsr','result','calls'))
    assert actual==wanted,(c,[a==b for a,b in zip(actual,wanted)],[(hex(p),v,q['public'].get(p))for p,v in public(m.memory).items()if v!=q['public'].get(p)][:6])
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    for cap in range(1,7):
        for tail,head,count,cb in itertools.product(range(cap),range(cap),(0,1,3,255),(-1,1,2)):
            yield Case(capacity=cap,tail=tail,head=head,count=count,callback=cb,connected=cb!=-1,fcsr=(tail+head)&3)
    for i,(rm,pat,cb,result,effects,count)in enumerate(itertools.product(range(4),range(10),(-1,1),(0,1,0x80000000,0xffffffff),(0,1,2,4,7),(0,3,128,255))):
        yield Case(fcsr=rm,pattern=pat,callback=cb,result=result,effects=effects,count=count,phase=8*(i&1),seed=i%3)
    for cap,tail,head in((127,126,1),(128,127,0),(255,0,127)):
        yield Case(capacity=cap,tail=tail,head=head,callback=-1)

def main():
    target_packet.prepare()
    fp32.prepare();ws=streams();seen=set();helpers=set();count=0
    for c in cases():
        ms=[check(w,c)for w in ws];a,b,d=ms
        assert abi(a)==abi(b)and a.memory==b.memory and a.trace==b.trace,(c,'raw ABI/physical memory/access correspondence')
        assert literal(a)==literal(d),(c,'normalized literal state')
        seen|={p for p in a.visits if ENTRY<=p<ENTRY+428};helpers|={p for p in a.visits if APPEND<=p<APPEND+160 or REMOVE<=p<REMOVE+88};count+=1
    assert seen==set(range(ENTRY,ENTRY+428,4))-{ENTRY+96*4},[hex(p)for p in set(range(ENTRY,ENTRY+428,4))-seen]
    assert helpers==(set(range(APPEND,APPEND+160,4))|set(range(REMOVE,REMOVE+88,4)))-{REMOVE+72},[hex(p)for p in helpers]
    cuts=0
    for c in(Case(),Case(callback=1,result=0,effects=7),Case(count=0,callback=2,connected=True)):
        m=Oracle(ws[0],c).run()
        for cut in range(m.all_accesses):
            ms=[]
            for w in ws:
                x=Oracle(w,c);x.cut=cut
                try:x.run();raise AssertionError('missed access boundary')
                except AccessBoundary:ms.append(x)
            assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace
            assert literal(ms[0])==literal(ms[2]);cuts+=1
    q=dict(cases=count,executions=count*3,streams=3,reachable_leaf_words=106,unreachable_retained_words=[96],original_callback_words_executed=61,callback_unreachable_retained_word='0x1515d078',
      original_raw_all_physical_accesses_and_memory_equal=True,raw_ABI_result_saved_state_all_FPR_HILO_FCSR_equal=True,raw_unpassed_volatile_GPR_literal_parity_claimed=False,
      normalized_literal_state_equal=True,access_cut_triples=cuts,independent_model_and_two_pointer_callback_mutations=True,four_rounding_modes=True,
      arbitrary_invalid_ring_termination_or_hardware_NaN_trap_acceptance_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'guest.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
