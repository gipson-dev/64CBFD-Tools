"""Complete original/raw/projected decay updater and original callbacks.

Concrete masked SSE tests supplement, not replace, the structural FP-order
proof. Invalid object pointers and billions of iterations are not executed.
"""
from dataclasses import dataclass
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_ring_parameter_decay_1515c534_programs import streams, ENTRY, TABLE, TIMER, SYMBOLS
from tools.tests import game_ring_parameter_decay_1515c534_fp32 as fp32
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=lambda x:x&0xffffffff
s8=lambda x:((x&255)^128)-128
s16=lambda x:((x&65535)^32768)-32768
bits=fp32.bits
ACTOR=0x30000;POINTS=0x50000;PARAMS=(0x60000,0x61000);MARK=0x70000
APPEND=0x1515cf9c;REMOVE=0x1515d030;OPAQUE=0x1515ffff
REGIONS=((ACTOR,0x9c),(POINTS,16*8))+tuple((p,0x3c)for p in PARAMS)+((TIMER,4),(MARK,4))
@dataclass(frozen=True)
class Case:
    flags:int=12;lifetime:int=1;limit_before:int=10;scale:int=2;limit:int=20;decay_before:int=10;stop:int=0;ticks:int=7;callback:int=-1;result:int=1;effects:int=0;pattern:int=0;fcsr:int=0;phase:int=0;count:int=3;head:int=3;connected:bool=False
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+165)&255 for i in range(-1024,256)}
    for p,n in REGIONS:m.update({p+i:(i*29+90)&255 for i in range(n)})
    m[ACTOR+0x25]=8;m[ACTOR+0x2c]=c.count&255;m[ACTOR+0x2d]=0;m[ACTOR+0x2e]=c.head
    put(m,ACTOR+0x94,POINTS);put(m,ACTOR+0x98,PARAMS[0]);put(m,ACTOR+0x1c,c.lifetime,2)
    vals=(bits(1.),bits(-.25),bits(.1),0,0x80000000,1,0x80000001,0x007fffff,0x00800000,0x7f7fffff)
    for i in range(32):put(m,POINTS+4*i,vals[(c.pattern+i)%len(vals)])
    for j,p in enumerate(PARAMS):
        put(m,p,vals[c.pattern%len(vals)]);put(m,p+0x34,vals[(c.pattern+2)%len(vals)]);put(m,p+8,bits(3.))
        m[p+0x14]=c.flags;m[p+0x1a]=c.limit;m[p+0x32]=c.stop;m[p+0x39]=c.callback&255
        put(m,p+0x2c,c.limit_before,2);put(m,p+0x2e,c.scale,2);put(m,p+0x30,c.decay_before,2)
    for i in range(3):put(m,ACTOR+0x10+4*i,bits(float(i+1)))
    put(m,TIMER,c.ticks);put(m,MARK,0)
    for i,t in enumerate((APPEND if c.connected else OPAQUE,REMOVE if c.connected else OPAQUE,0)):put(m,TABLE+4*i,t)
    return m
def public(m):return{p:m[p]for a,n in REGIONS for p in range(a,a+n)}
def canonical(m):return bytes(m[p+i]for p,n in REGIONS for i in range(n))
def callback(m,c):
    if not c.connected:
        if c.effects&1:put(m,ACTOR+0x98,PARAMS[1]);put(m,ACTOR+0x1c,2,2)
        if c.effects&2:
            m[PARAMS[0]+0x14]=12;m[PARAMS[0]+0x1a]=99;m[PARAMS[0]+0x32]=0;put(m,PARAMS[0]+0x2c,8,2);put(m,PARAMS[0]+0x30,8,2)
        if c.effects&4:put(m,PARAMS[0],bits(8.));put(m,PARAMS[0]+0x34,bits(.5));put(m,TIMER,5)
        put(m,MARK,c.result);return U(c.result)
    if c.callback==0:
        count=s8(m[ACTOR+0x2c]);cap=m[ACTOR+0x25]
        if count<cap-1:
            head=s8(m[ACTOR+0x2e]);m[ACTOR+0x2c]=(count+1)&255
            for i in range(3):put(m,POINTS+16*head+4*i,read(m,ACTOR+0x10+4*i))
            put(m,POINTS+16*head+12,read(m,PARAMS[0]+8));m[ACTOR+0x2e]=(head+1)&255
            if s8(m[ACTOR+0x2e])==cap:m[ACTOR+0x2e]=0
        else:m[PARAMS[0]+0x39]=255
        return 1
    assert c.callback==1
    count=s8(m[ACTOR+0x2c])
    if count<3:return 0
    m[ACTOR+0x2c]=(count-1)&255;m[ACTOR+0x2e]=(s8(m[ACTOR+0x2e])-1)&255
    if s8(m[ACTOR+0x2e])<0:m[ACTOR+0x2e]=(m[ACTOR+0x25]-1)&255
    return 1
def reference(initial,c):
    m=dict(initial);csr=c.fcsr;ops=[];calls=[];p=read(m,ACTOR+0x98);rejected=False
    if s8(m[p+0x39])!=-1:
        calls.append((read(m,TABLE+4*s8(m[p+0x39])),(ACTOR,p)));rejected=callback(m,c)==0
    iterations=0
    if not rejected:
        life=s16(read(m,ACTOR+0x1c,2))
        if m[p+0x14]&4 and life<s16(read(m,p+0x2c,2)):
            limit=life*s16(read(m,p+0x2e,2))
            if limit<m[p+0x1a]:m[p+0x1a]=limit&255
        if m[p+0x14]&8 and s16(read(m,ACTOR+0x1c,2))<s16(read(m,p+0x30,2))and m[p+0x32]==0:
            n=read(m,TIMER);assert 0<=n<=32,('outside bounded concrete count domain',n,c)
            for _ in range(n):
                a,b=read(m,p),read(m,p+0x34);ops.append((a,b));v,flags=fp32.operation(a,b,2,csr&3);csr=fp32.update_fcsr(csr,flags);put(m,p,v);iterations+=1
    return dict(public=public(m),ops=ops,fcsr=csr,result=int(not rejected),calls=calls,iterations=iterations)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.fp=[];code={}if connected is None else dict(connected)
        if c.connected:
            for p,n in((APPEND,40),(REMOVE,22)):code.update(zip(range(p,p+4*n,4),struct.unpack('>%dI'%n,(O/('func_%08X-original.bin'%p)).read_bytes())))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(ACTOR,)if arguments is None else arguments,connected=code)
        self.fcsr=c.fcsr;self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==2:
            ft,fs,fd=w>>16&31,w>>11&31,w>>6&31;a,b=self.f[fs],self.f[ft];v,flags=fp32.operation(a,b,2,self.fcsr&3);self.fcsr=fp32.update_fcsr(self.fcsr,flags);self.f[fd]=v;self.fp.append((a,b));self.r[0]=0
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
    m=Oracle(words,c).run();q=reference(m.initial,c);actual=(public(m.memory),m.fp,m.fcsr,m.r[2],m.calls);wanted=tuple(q[n]for n in('public','ops','fcsr','result','calls'))
    assert actual==wanted,(c,[a==b for a,b in zip(actual,wanted)],[(hex(p),v,q['public'].get(p))for p,v in public(m.memory).items()if v!=q['public'].get(p)][:6])
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];return m
def cases():
    for flags,life,scale,limit in itertools.product((0,4,8,12,255),(-32768,-1,0,1,9,10,32767),(-32768,-1,0,1,32767),(0,1,255)):
        yield Case(flags=flags,lifetime=life,scale=scale,limit=limit,ticks=(life&7))
    for i,(ticks,rm,pattern)in enumerate(itertools.product(range(21),range(4),range(10))):yield Case(ticks=ticks,fcsr=rm,pattern=pattern,phase=8*(i&1))
    for cb,result,effects,stop,life in itertools.product((-1,0,1),(0,1,0x80000000,0xffffffff),(0,1,2,4,7),(0,1,255),(1,10)):
        yield Case(callback=cb,result=result,effects=effects,stop=stop,lifetime=life)
    for cb,count,head,rm in itertools.product((0,1),(0,1,2,3,7,255),(0,3,7),range(4)):
        yield Case(callback=cb,connected=True,count=count,head=head,fcsr=rm)
def main():
    target_packet.prepare()
    fp32.prepare();ws=streams();seen=set();helpers=set();count=0
    for c in cases():
        a,b,d=[check(w,c)for w in ws];assert abi(a)==abi(b)and a.memory==b.memory and a.trace==b.trace,(c,'raw ABI/physical memory/access correspondence');assert literal(a)==literal(d),(c,'normalized literal state')
        seen|={p for p in a.visits if ENTRY<=p<ENTRY+448};helpers|={p for p in a.visits if APPEND<=p<APPEND+160 or REMOVE<=p<REMOVE+88};count+=1
    assert seen==set(range(ENTRY,ENTRY+448,4)),[hex(p)for p in set(range(ENTRY,ENTRY+448,4))-seen]
    assert helpers==(set(range(APPEND,APPEND+160,4))|set(range(REMOVE,REMOVE+88,4)))-{REMOVE+72}
    cuts=0
    for c in(Case(),Case(callback=0,result=0,effects=7),Case(callback=1,connected=True,count=3,head=0)):
        m=Oracle(ws[0],c).run()
        for cut in range(m.all_accesses):
            ms=[]
            for w in ws:
                x=Oracle(w,c);x.cut=cut
                try:x.run();raise AssertionError('missed access boundary')
                except AccessBoundary:ms.append(x)
            assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace;assert literal(ms[0])==literal(ms[2]);cuts+=1
    q=dict(cases=count,executions=count*3,streams=3,reachable_leaf_words=112,original_callback_words_executed=61,original_raw_all_physical_accesses_and_memory_equal=True,
      raw_ABI_result_saved_state_all_FPR_HILO_FCSR_equal=True,raw_unpassed_volatile_GPR_literal_parity_claimed=False,normalized_literal_state_equal=True,access_cut_triples=cuts,
      independent_model_signed16_product_byte_narrowing_and_two_pointer_callback_mutations=True,all_counts_0_to20_and_four_rounding_modes=True,huge_counts_or_hardware_NaN_trap_acceptance_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'guest.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
