"""Independent packet contract plus original leaf/wrapper execution and fault prefixes.

Collision and the base factory remain bounded providers. Original and padded
private states are literal; raw physical volatile register identity is excluded.
"""
from tools.tests.game_crossing_effect_150e5fd0_match_qualify import *
from dataclasses import dataclass,replace
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests import game_axis_quad_vertices_150db2d8_guest as fp
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_random_selector_outputs_match import next_seed
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
OWNER=0x30000;OTHER=0x50000;OUTPUT=0x70000;ZONES=0x800dbef4;ZONEBANK=0x90000;SEED=0x800885b0
HIT=0x150ac9c0;ZONE=0x15145c90;DOT=0x15144a74;RNG=0x150ada20;FACTORY=0x1513d524;BASEFACTORY=0x1513d2f0;COPY=0x10022ec0
U=lambda v:v&0xffffffff
S=lambda v:(v&0x7fffffff)-(v&0x80000000)
BITS=fp.bits;FLOAT=fp.floating
DI=set(range(88))-{1,6,7,*range(70,88)}
PI={0,44}
def data(m,p,n):return bytes(m[U(p+i)]for i in range(n))
def public(m,c):return {p:v for p,v in m.items()if not STACK+c.phase-2048<=p<STACK+c.phase+512}
@dataclass(frozen=True)
class Case:
    position:tuple=(BITS(2.),BITS(-3.),BITS(4.))
    direction:tuple=(BITS(1.),BITS(0.),BITS(-1.))
    normal:tuple=(BITS(1.),BITS(2.),BITS(3.))
    speed:int=BITS(.5)
    width:int=BITS(20.)
    height:int=BITS(30.)
    channel:int=0x123400ff
    context:int=0x87654321
    trace:int=1
    subtype:int=0xabcde181
    lifetime:int=0xabcd8001
    callback:int=0x123456ff
    hit:int=1
    zone:int=0
    zoneflag:int=0
    dot:int=BITS(-1.)
    integers:tuple=(1,0)
    success:int=1
    mutation:int=0
    private:int=0
    alias:int=0
    connected:int=0
    phase:int=0
    seed:int=0
    rm:int=0
def args(c):return tuple(map(U,(OWNER,OWNER if c.alias==1 else OTHER,c.speed,c.width,c.height,c.channel,c.context,c.trace,c.subtype,c.lifetime,c.callback)))
def fixture(c):
    m={}
    for p,n in((STACK+c.phase-2048,2560),(OWNER,512),(OTHER,512),(OUTPUT,512),(ZONES,4),(ZONEBANK,1920),(SEED,8)):
        for i in range(n):assert p+i not in m,('Fixture overlap',hex(p+i));m[p+i]=(i*17+c.seed*13+165)&255
    for p,v in((OWNER,c.position),(OTHER,c.direction)):
        for i,b in enumerate(v):put(m,p+4*i,b)
    put(m,ZONES,ZONEBANK);put(m,SEED,0x123456789abcdef0^c.seed,8)
    for i in range(12):m[ZONEBANK+160*i+111]=c.zoneflag
    return m
def result(c):return OWNER+64 if c.alias==2 else OUTPUT
def effects(m,c,t,n,h,d,p):
    if t==HIT and c.mutation&1:
        for a in(OWNER,OTHER):
            for i in range(3):put(m,a+4*i,BITS(float(n+i+8)))
    if t==RNG and c.mutation&2:
        for a in(OWNER,OTHER):
            for i in range(3):put(m,a+4*i,BITS(float(n+i+12)))
    if t==RNG and c.private==1 and n==1:
        for i in range(4,11):put(m,h+4*i,0x91738000+i)
    if t==RNG and c.private==2 and n==2:put(m,h-240+76,0x42)
    if t==FACTORY and c.mutation&4:
        for i in(0,1,6,7,70,87):m[d+i]^=0x5a
    if t==COPY and c.mutation&8:
        for i in(0,1,24,40,44,47):m[p+i]^=0x5a
    if t==COPY and c.private==3:put(m,h-4,0x12348000)
def snapshots(m,d,p):return data(m,d,88),data(m,p,48),data(m,OWNER,512),data(m,OTHER,512),data(m,OUTPUT,512)
class Reference:
    def __init__(self,m,c,home=None):
        self.m=dict(m);self.c=c;self.h=STACK+c.phase if home is None else home;self.d=self.h-92;self.p=self.h-140;self.calls=[];self.snaps=[];self.ops=[];self.csr=c.rm;self.ri=0;self.value=0
    def record(self,t,a):self.calls.append((t,tuple(map(U,a))));self.snaps.append(snapshots(self.m,self.d,self.p))
    def calc(self,a,b,fn):
        self.ops.append((fn,a,b,self.csr));v,flags=fp.arithmetic(a,b,fn,self.csr&3);self.csr=(self.csr&~0x3f000)|flags;return v
    def call(self,t,a=()):
        self.record(t,a);m=self.m;c=self.c
        if t==HIT:
            effects(m,c,t,1,self.h,self.d,self.p)
            for i,v in enumerate(c.normal):put(m,a[8+i],v)
            put(m,a[6],BITS(7.));put(m,a[7],BITS(9.));put(m,a[12],c.zone);return c.hit
        if t==ZONE:return 1 if S(a[0])<0 else int(bool(m[read(m,ZONES)+a[0]*160+111]&128))
        if t==DOT:
            if not c.connected&2:return c.dot
            v=[self.calc(read(m,a[0]+4*i),read(m,a[1]+4*i),2)for i in range(3)]
            return self.calc(self.calc(v[0],v[1],0),v[2],0)
        if t==RNG:
            self.ri+=1;effects(m,c,t,self.ri,self.h,self.d,self.p)
            if c.connected&4:v=next_seed(read(m,SEED,8));put(m,SEED,v,8);return U(v)
            return U(c.integers[self.ri-1])
        if t==FACTORY:
            if c.connected&8:self.record(BASEFACTORY,(a[0],0x800a4aa0,*a[1:6],0,0,*a[6:]))
            effects(m,c,FACTORY,1,self.h,self.d,self.p);v=result(c)if c.success else 0
            if v:
                for i in range(88):m[v+24+i]=m[self.d+i]
            return v
        assert t==COPY and a[2]==48
        effects(m,c,COPY,1,self.h,self.d,self.p)
        for i in range(a[2]):m[a[0]+i]=m[a[1]+i]
        return a[0]
    def run(self):
        m=self.m;c=self.c;d=self.d;p=self.p;h=self.h
        for off,v,n in((0,65,1),(2,0x2301,2),(8,0,4),(12,0,4),(16,0,1),(17,0,1),(18,0,1),(19,255,1),(69,255,1),(20,c.width,4),(4,read(m,h+38,2),2),(68,m[h+35],1),(24,read(m,h+16),4)):
            put(m,d+off,v,n)
        for off,a in((28,OWNER),(40,OWNER if c.alias==1 else OTHER)):
            for i in range(12):m[d+off+i]=m[a+i]
        for off,v,n in((52,0,4),(56,c.speed,4),(60,0,4),(64,1,4)):put(m,d+off,v,n)
        m[p]=0;m[p+44]=m[h+43]
        if m[h+31]:
            a=(*[read(m,OWNER+4*i)for i in range(3)],*[read(m,(OWNER if c.alias==1 else OTHER)+4*i)for i in range(3)],p+16,p+20,p+4,p+8,p+12,0,h-144,0,0)
            if self.call(HIT,a)and self.call(ZONE,(read(m,h-144),)):
                m[p]|=1
                for i in range(3):put(m,h-156+4*i,self.calc(read(m,p+4+4*i),read(m,d+28+4*i),1))
                side=self.call(DOT,(h-156,p+4));put(m,p+40,BITS(-1. if FLOAT(side)<0. else 1.))
        first=2 if self.call(RNG)&1 else 0;put(m,h-164,first)
        second=1 if self.call(RNG)&1 else 0;first=read(m,h-164)
        v=self.call(FACTORY,(d,15,21,0,15,U(first|second),48,m[h+23],read(m,h+24)))
        if v:
            put(m,h-4,v);self.call(COPY,(v+272,p,48));v=read(m,h-4)
        self.value=v;return self
def helpers(c):
    code={}
    for bit,t,name in((1,ZONE,'func_15145C90'),(2,DOT,'func_15144A74'),(4,RNG,'func_150ADA20'),(8,FACTORY,'func_1513D524'),(16,COPY,'memcpy')):
        if c.connected&bit:
            b=(O/('original-'+name+'.bin')).read_bytes();code.update(zip(range(t,t+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
    return code
class Machine(Instructions):
    def __init__(self,w,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.c=c;self.h=STACK+c.phase;self.d=self.h-92;self.p=self.h-140;self.ri=0;self.fp_operations=[];self.snaps=[];code=helpers(c);code.update(connected or{})
        super().__init__(w,fixture(c)if memory is None else memory,c,entry=entry,arguments=args(c)if arguments is None else arguments,connected=code)
        self.initial=dict(self.memory);self.fcsr=c.rm;self.before_f=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in(0,1,2):
            a,b=self.f[fs],self.f[rt];self.fp_operations.append((fn,a,b,self.fcsr));self.f[fd],flags=fp.arithmetic(a,b,fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags
        else:super().execute(w)
    def record_call(self,t):
        count={HIT:15,ZONE:1,DOT:2,RNG:0,FACTORY:9,BASEFACTORY:12,COPY:3}.get(t);assert count is not None,hex(t)
        a=tuple(map(U,self.arguments(count)))
        if t==HIT:a=(self.f[12],self.f[14],*a[2:])
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.snaps.append(snapshots(self.memory,self.d,self.p))
        if t==RNG:self.ri+=1;effects(self.memory,self.c,t,self.ri,self.h,self.d,self.p)
        if t==COPY:effects(self.memory,self.c,COPY,1,self.h,self.d,self.p)
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];m=self.memory;value=0;fv=None
        if t==HIT:
            effects(m,c,t,1,self.h,self.d,self.p)
            for i,v in enumerate(c.normal):put(m,a[8+i],v)
            put(m,a[6],BITS(7.));put(m,a[7],BITS(9.));put(m,a[12],c.zone);value=c.hit
        elif t==ZONE:value=1 if S(a[0])<0 else int(bool(m[read(m,ZONES)+160*a[0]+111]&128))
        elif t==DOT:fv=c.dot
        elif t==RNG:value=c.integers[self.ri-1]
        elif t in(FACTORY,BASEFACTORY):
            effects(m,c,FACTORY,1,self.h,self.d,self.p);value=result(c)if c.success else 0
            if value:
                for i in range(88):m[value+24+i]=m[self.d+i]
        else:
            assert t==COPY and a[2]==48
            for i in range(a[2]):m[a[0]+i]=m[a[1]+i]
            value=a[0]
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if fv is not None:self.f[0]=fv
def streams():return struct.unpack('>152I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS))
def observation(m):return public(m.memory,m.c),m.calls,m.snaps,m.fp_operations,m.fcsr,m.r[2]
def state(m):return m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.snaps,m.fp_operations,m.trace,m.current_pc,m.delay_of,m.condition
def check(w,c):
    m=Machine(w,c);r=Reference(m.initial,c).run();m.run();a=observation(m);b=(public(r.m,c),r.calls,r.snaps,r.ops,r.csr,r.value)
    assert a==b,dict(case=str(c),components=[x==y for x,y in zip(a,b)],calls=list(zip(m.calls,r.calls)),FP=list(zip(m.fp_operations,r.ops)))
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    return m
def cases():
    rows=[Case(trace=t,hit=hit,zone=z,zoneflag=f,dot=dot,success=s,integers=ints,rm=rm,seed=i)for i,(t,hit,z,f,dot,s,ints,rm)in enumerate(itertools.product((0,1),(0,1),(-1,0,3),(0,128),(BITS(-1.),0,BITS(1.),0x7fc12345),(0,1),((0,0),(0,1),(1,0),(1,1)),range(4))) ]
    rows=rows[::7]+[Case(connected=31,zone=z,zoneflag=f,normal=normal,success=s,integers=(a,b),mutation=e,phase=8,rm=rm,seed=i)for i,(z,f,normal,s,a,b,e,rm)in enumerate(itertools.product((-1,0,3),(0,128),((BITS(1.),BITS(2.),BITS(3.)),(BITS(-2.),0,BITS(-3.))),(0,1),(0,1),(0,1),(0,15),range(4)))]
    rows +=[Case(private=p,mutation=e,alias=alias,connected=mode,trace=t,seed=i)for i,(p,e,alias,mode,t)in enumerate(itertools.product(range(4),(0,15),range(3),(0,31),(0,1)))]
    rows +=[Case(lifetime=v,callback=v,channel=v,trace=v,subtype=v,connected=mode,rm=rm)for v,mode,rm in itertools.product((0,1,127,128,255,32767,32768,65535,0xffffffff),(0,31),range(4))]
    return rows
def main():
    dest=O/'guest-v13.json';assert not dest.exists();programs=streams();assert programs[0]==programs[2];rows=cases();seen=set()
    for c in rows:
        ms=[check(w,c)for w in programs];assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and observation(ms[0])==observation(ms[1]);assert state(ms[0])==state(ms[2]);seen|=set(ms[0].visits)
    missing={i for i in range(152)if ENTRY+4*i not in seen};assert missing<={106,107},missing
    cuts=0
    for c in(Case(trace=0,success=0),Case(),Case(private=2,mutation=15),Case(connected=31)):
        full=Machine(programs[0],c).run()
        for cut in range(full.all_accesses):
            ms=[]
            for w in programs:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:ms.append(m)
                else:raise AssertionError('Missing access cut')
            assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and ms[0].calls==ms[1].calls and ms[0].fp_operations==ms[1].fp_operations and ms[0].fcsr==ms[1].fcsr;assert state(ms[0])==state(ms[2]);cuts+=1
    coverage={hex(t):sum(t+4*i in seen for i in range(n))for t,n in((ZONE,16),(DOT,13),(RNG,18),(FACTORY,28),(COPY,11))}
    row=dict(passed=True,cases=len(rows),executions=len(rows)*3,root_words_visited=152-len(missing),unreachable_duplicate_FP_move_words=sorted(missing),helper_words_visited=coverage,complete88_descriptor_and48_payload_bytes_observed=True,descriptor_initialized_bytes=len(DI),no_trace_payload_initialized_bytes=len(PI),all_four_RM_arithmetic=True,comparison_FCSR_exceptions_not_modeled=True,raw_same_memory_accesses_calls_FP_and_modeled_FCSR=True,original_padded_complete_literal_private_and_fault_states_equal=True,collision_and_base_factory_bounded=True,access_cuts=cuts,access_cut_runs=cuts*3,portable_retained_byte_values_and_hardware_not_claimed=True,source_installed=INSTALLED,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
