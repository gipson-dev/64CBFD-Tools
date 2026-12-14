"""Independent complete descriptor/payload model and connected RNG/factory code.

Guest stack bytes include all retained packet padding. Portable C padding,
invalid private-home writes and R4300 hardware exception behavior are separate.
"""
from tools.tests.game_attached_owner_effect_150f0bec_match_qualify import *
from dataclasses import dataclass,replace
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_random_selector_outputs_match import next_seed
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
OWNER=0x30000;OTHER=0x50000;OUTPUT=0x70000;RNG=0x150ADA20;RF=0x150ADA68;FACTORY=0x15130280;COPY=0x10022ec0;ALLOC=0x15167A68;SEED=0x800885b0;SCALE=0x8009f740;VECTOR=0x800a5480
BITS=q.bits;FLOAT=q.floating;U=lambda v:v&0xffffffff
DI=set(range(112))-{0x67,0x6a,0x6b};PI=set(range(20))-{5,6,7}
def data(m,p,n):return bytes(m[U(p+i)]for i in range(n))
def public(m,c):return {p:v for p,v in m.items()if not STACK+c.phase-2048<=p<STACK+c.phase+512}
elf=(B/'conker/build/conker.us.elf').read_bytes()
def original_data(at,n):p=elf_slot_offset(elf,at,n);return elf[p:p+n]
CONSTANTS={at:struct.unpack('>I',original_data(at,4))[0]for at in(0x800a1860,0x800a1864,0x800a1868,0x800a186c,SCALE)}
VECTOR_BYTES=original_data(VECTOR,12)
@dataclass(frozen=True)
class Case:
    actor:int=OWNER
    integers:tuple=(0,1)
    reals:tuple=(BITS(.125),BITS(.5),BITS(.75))
    success:int=1
    mutation:int=0
    private:int=0
    alias:int=0
    connected:int=0
    phase:int=0
    seed:int=0
    rm:int=0
    position:tuple=(BITS(10.5),BITS(-12.25),BITS(3.75))
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for p,n in((OWNER,4096),(OTHER,4096),(OUTPUT,512)):
        assert p+n<=STACK+c.phase-2048 or p>=STACK+c.phase+512,('Public bank overlaps guest stack',hex(p),hex(STACK+c.phase))
        assert not any(p+i in m for i in range(n)),('Overlapping fixture bank',hex(p))
        m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for j,p in enumerate((OWNER,OTHER)):
        for i,v in enumerate(c.position):put(m,p+0x14+4*i,v^(0x80000000 if j else 0))
        m[p+0x3b]=(c.seed+j*57)&255
    for p,v in CONSTANTS.items():put(m,p,v)
    m.update({VECTOR+i:v for i,v in enumerate(VECTOR_BYTES)});put(m,SEED,(0x123456789abcdef0^c.seed)&((1<<64)-1),8)
    return m
def result(c):return OWNER+0x100 if c.alias else OUTPUT
def effects(m,c,t,number,h,d,p):
    if t in(RNG,RF):
        if c.mutation&1:
            for a in(OWNER,OTHER):
                m[a+0x3b]=(m[a+0x3b]+17+number)&255
                for i in range(3):put(m,a+0x14+4*i,BITS((number+i+1)*.25))
            for i in range(3):put(m,VECTOR+4*i,BITS(number+i+.5))
        if c.mutation&2:
            for i,a in enumerate((0x800a1860,0x800a1864,0x800a1868,0x800a186c)):put(m,a,BITS((number+i+1)*.125))
        if c.private==1 and t==RNG and number==1:put(m,h,OTHER)
        if c.private==2 and t==RNG and number==2:put(m,h-176+0x20,0xdead8040)
    if t==FACTORY and c.mutation&4:
        for i in(0,0x24,0x67,0x6a,0x6b):m[d+i]^=(number*13+0x55)&255
    if t==COPY and c.mutation&8:
        for i in range(20):m[p+i]^=(i*3+0x35)&255
def snapshots(m,d,p):return data(m,d,112),data(m,p,20),data(m,OWNER,4096),data(m,OTHER,4096),data(m,OUTPUT,512)
class Reference:
    def __init__(self,m,c,home=None):
        self.m=dict(m);self.c=c;self.h=STACK+c.phase if home is None else home;self.d=self.h-112;self.p=self.h-132;self.calls=[];self.snaps=[];self.ops=[];self.csr=c.rm;self.ri=0;self.fi=0
    def record(self,t,a):self.calls.append((t,tuple(map(U,a))));self.snaps.append(snapshots(self.m,self.d,self.p))
    def calc(self,a,b,fn):
        self.ops.append((fn,a,b,self.csr));v,flags=q.arithmetic(a,b,fn,self.csr&3);self.csr=(self.csr&~0x3f000)|flags;return v
    def call(self,t,a=()):
        self.record(t,a);m=self.m;c=self.c
        if t==RNG:
            self.ri+=1;effects(m,c,t,self.ri,self.h,self.d,self.p)
            if c.connected&2:v=next_seed(read(m,SEED,8));put(m,SEED,v,8);return U(v)
            return U(c.integers[self.ri-1])
        if t==RF:
            self.fi+=1;effects(m,c,t,self.fi,self.h,self.d,self.p)
            if c.connected&2:
                v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v&=65535;self.ops.append((32,v,0,self.csr));self.csr&=~0x3f000;return self.calc(BITS(float(v)),read(m,SCALE),2)
            return c.reals[self.fi-1]
        if t==COPY:
            if a[1]==self.p:effects(m,c,t,1,self.h,self.d,self.p)
            for i in range(a[2]):m[U(a[0]+i)]=m[U(a[1]+i)]
            return a[0]
        assert t==FACTORY
        if c.connected&4:self.record(ALLOC,(0x52,1,188,1,255,1))
        effects(m,c,FACTORY,1,self.h,self.d,self.p);v=result(c)if c.success else 0
        if v:
            if c.connected&4:self.call(COPY,(v+0x10,self.d,112))
            else:
                for i in range(112):m[v+0x10+i]=m[self.d+i]
            m[v+0x9c]=0
        return v
    def run(self):
        m=self.m;c=self.c;d=self.d;p=self.p
        fields=((0x1d,43,1),(8,0x4403,2),(0,0x200005,4),(4,0x70600,4),(0xa,300,2),(0xc,0,4),(0x10,0,4),*((i,v,1)for i,v in enumerate((255,255,255,255,255,217,160,255,255),0x14)),(0x2c,BITS(250.),4),(0x28,BITS(250.),4))
        for off,v,n in fields:put(m,d+off,v,n)
        for i in range(3):put(m,d+0x30+4*i,read(m,OWNER+0x14+4*i))
        for off in(0x3c,0x48):
            for i in range(12):m[d+off+i]=m[VECTOR+i]
        for off,v,n in((0x1e,1,2),(0x20,255,2),(0x22,1,2),(0x54,0,4),(0x24,BITS(1.),4)):put(m,d+off,v,n)
        put(m,self.h,OWNER);one=0x40 if self.call(RNG)&1 else 0;owner=read(m,self.h);put(m,self.h-176+0x20,one);put(m,self.h,owner)
        two=0x80 if self.call(RNG)&1 else 0;one=read(m,self.h-176+0x20);owner=read(m,self.h)
        put(m,d+0x58,two|one|0x4c000)
        for off,v,n in((0x60,6,1),(0x61,6,1),(0x62,37,1),(0x63,255,1),(0x64,255,1),(0x65,10,1),(0x5c,0,4),(0x66,255,1),(0x68,0,2)):put(m,d+off,v,n)
        put(m,p,owner);put(m,d+0x6c,read(m,0x800a1860));m[p+4]=m[owner+0x3b]
        for i,at in enumerate((0x800a1864,0x800a1868,0x800a186c)):
            v=self.call(RF);v=self.calc(v,v,0);put(m,p+8+4*i,self.calc(v,read(m,at),2))
        v=self.call(FACTORY,(d,1,0,20,255,1))
        if v:self.call(COPY,(v+0xa8,p,20))
        return self
def helpers(c):
    code={}
    for bit,t,name in((1,COPY,'memcpy'),(2,RNG,'func_150ADA20'),(2,RF,'func_150ADA68'),(4,FACTORY,'func_15130280')):
        if c.connected&bit:
            b=(O/('original-'+name+'.bin')).read_bytes();code.update(zip(range(t,t+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
    return code
class Machine(Instructions):
    def __init__(self,w,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.c=c;self.h=STACK+c.phase;self.d=self.h-112;self.p=self.h-132;self.ri=0;self.fi=0;self.fp_operations=[];self.snaps=[];code=helpers(c);code.update(connected or{})
        super().__init__(w,fixture(c)if memory is None else memory,c,entry=entry,arguments=(OWNER,)if arguments is None else arguments,connected=code)
        self.initial=dict(self.memory);self.fcsr=c.rm;self.before_f=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in(0,1,2):
            a,b=self.f[fs],self.f[rt];self.fp_operations.append((fn,a,b,self.fcsr));self.f[fd],flags=q.arithmetic(a,b,fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags
        elif op==17 and rs==20 and fn==32:
            a=self.f[fs];self.fp_operations.append((32,a,0,self.fcsr));self.f[fd]=BITS(float((a^0x80000000)-0x80000000));self.fcsr&=~0x3f000
        else:super().execute(w)
    def record_call(self,t):
        count={RNG:0,RF:0,FACTORY:6,COPY:3,ALLOC:6}.get(t);assert count is not None,hex(t);a=tuple(map(U,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.snaps.append(snapshots(self.memory,self.d,self.p))
        if t in(RNG,RF):
            if t==RNG:self.ri+=1;n=self.ri
            else:self.fi+=1;n=self.fi
            effects(self.memory,self.c,t,n,self.h,self.d,self.p)
        if t==ALLOC:effects(self.memory,self.c,FACTORY,1,self.h,self.d,self.p)
        if t==COPY and a[1]==self.p:effects(self.memory,self.c,COPY,1,self.h,self.d,self.p)
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];value=0;fv=None
        if t==RNG:value=c.integers[self.ri-1]
        elif t==RF:fv=c.reals[self.fi-1]
        elif t==ALLOC:value=result(c)if c.success else 0
        elif t==FACTORY:
            effects(self.memory,c,t,1,self.h,self.d,self.p);value=result(c)if c.success else 0
            if value:
                for i in range(112):self.memory[value+0x10+i]=self.memory[self.d+i]
                self.memory[value+0x9c]=0
        else:
            assert t==COPY
            for i in range(a[2]):self.memory[U(a[0]+i)]=self.memory[U(a[1]+i)]
            value=a[0]
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if fv is not None:self.f[0]=fv
def streams():
    truth=struct.unpack('>151I',(O/'original-target.bin').read_bytes());return truth,tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS))
def observation(m):return public(m.memory,m.c),m.calls,m.snaps,m.fp_operations,m.fcsr
def state(m):return m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.snaps,m.fp_operations,m.trace,m.current_pc,m.delay_of,m.condition
def check(w,c):
    m=Machine(w,c);r=Reference(m.initial,c).run();m.run();a=observation(m);b=(public(r.m,c),r.calls,r.snaps,r.ops,r.csr)
    assert a==b,dict(case=str(c),components=[x==y for x,y in zip(a,b)],call_diff=[(i,x,y)for i,(x,y)in enumerate(zip(m.calls,r.calls))if x!=y],fp_diff=[(i,x,y)for i,(x,y)in enumerate(zip(m.fp_operations,r.ops))if x!=y][:3])
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    return m
def cases():
    rows=[Case(integers=(a,b),success=s,mutation=e,rm=rm,connected=mode,seed=i)for i,(a,b,s,e,rm,mode)in enumerate(itertools.product((0,1,0x80000000,0xffffffff),(0,1),(0,1),(0,1,2,4,8,15),range(4),(0,7)))]
    rows +=[Case(integers=(a,b),success=1,private=p,alias=alias,phase=8,rm=rm,connected=mode)for a,b,p,alias,rm,mode in itertools.product((0,1),(0,1),(1,2),(0,1),range(4),(0,7))]
    rows +=[Case(seed=i,connected=7,success=i&1,mutation=i&3,rm=i&3)for i in range(128)]
    rows +=[Case(reals=(v,v,v),position=(v,v,v),rm=rm)for v,rm in itertools.product((0,0x80000000,1,0x80000001,BITS(-.25),BITS(1.),BITS(65536.5)),range(4))]
    return rows
def main():
    dest=O/'guest-v13.json';assert not dest.exists();programs=streams();assert programs[0]==programs[2];rows=cases();seen=set()
    for c in rows:
        ms=[check(w,c)for w in programs];assert observation(ms[0])==observation(ms[1])and ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace,(c,'raw state');assert state(ms[0])==state(ms[2]);seen|=set(ms[0].visits)
    assert set(range(ENTRY,ENTRY+604,4))<=seen
    # Only type1/NULL-source branches of the factory are reachable from root.
    helper_coverage={hex(t):sum(t+4*i in seen for i in range(n))for t,n in((RNG,18),(RF,25),(FACTORY,61),(COPY,11))}
    cuts=0
    for c in(Case(success=0),Case(),Case(mutation=15,private=1),Case(connected=7)):
        m=Machine(programs[0],c).run()
        for cut in range(m.all_accesses):
            ms=[]
            for w in programs:
                z=Machine(w,c);z.cut=cut
                try:z.run()
                except AccessBoundary:ms.append(z)
                else:raise AssertionError('Missing access cut')
            assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and ms[0].calls==ms[1].calls and ms[0].fp_operations==ms[1].fp_operations and ms[0].fcsr==ms[1].fcsr;assert state(ms[0])==state(ms[2]);cuts+=1
    row=dict(passed=True,cases=len(rows),executions=len(rows)*3,root_words_visited=151,helper_words_visited=helper_coverage,all_full112_descriptor_and20_payload_bytes_observed=True,descriptor_initialized_bytes=len(DI),payload_initialized_bytes=len(PI),original_and_padded_complete_literal_private_and_fault_states_equal=True,raw_same_memory_ordered_accesses_calls_and_FP_FCSR=True,raw_caller_clobbered_register_identity_not_claimed=True,access_cuts=cuts,access_cut_runs=cuts*3,all_four_RM=True,connected_factory_limited_to_actual_type1_NULL_source=True,allocator_bounded=True,portable_C_padding_private_home_and_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
