"""Independent transformed quad model and bounded connected original helpers.

Finite binary32 tests qualify ordering, not R4300 hardware exception behavior.
The original matrix builder runs with six deterministic, explicitly bounded
trig providers. No sine/cosine implementation or gameplay is qualified here.
"""
from tools.tests.game_transformed_quad_150cd59c_match_qualify import O,B,R,ENTRY,FN,RAW,SYMBOLS,payload,bound_blob,elf_slot_offset
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
from tools.tests.game_payload_effect_factory_oracle import FactoryOracle
from dataclasses import dataclass,replace
import itertools,json,math,struct
ACTOR=q.ACTOR;BUFFER=q.BUFFER;ALT=q.ALT;STACK=q.STACK;PAGE=q.PAGE
BACKEND=q.BACKEND;COPY=q.COPY;ALLOC=q.ALLOC;BUILD=0x150A8050;POINT=0x150A7960
SIN=0x150AD780;COS=0x150AD78C;CONSTANT=0x8009F6C0
put=q.put;read=q.read;bits=q.bits;floating=q.floating;U=q.u32;half=q.half
constant=read(dict(enumerate((B/'conker/build/conker.us.elf').read_bytes())),elf_slot_offset((B/'conker/build/conker.us.elf').read_bytes(),CONSTANT,4))

@dataclass(frozen=True)
class Case(q.Case):
    motion:int=bits(-1.)
    pattern:int=0
    outputs:tuple=(bits(10.5),bits(-12.25),bits(3.75))

def output(c):return ACTOR+0x20 if c.alias==3 else q.output(c)
def fixture(c):
    m=q.fixture(c)
    for off,v in ((0x40,bits(30.)),(0x44,bits(-45.)),(0x48,bits(90.)),(0x4c,bits(.25)),(0x50,bits(-.5)),(0x54,bits(.75)),(0x114,c.motion)):
        put(m,ACTOR+off,v)
    put(m,CONSTANT,constant)
    if c.private==1:put(m,q.slot(c,1),ALT)
    return m

def effect(m,c,t,n,home):
    frame=home-216
    if t==BACKEND and c.private==1:put(m,home+4,0xabcd0001)
    if t==COPY and n==1:
        if c.mutation&1:put(m,q.slot(c),ALT);put(m,ACTOR+0x2c,bits(-4.75))
        if c.redirect:put(m,frame+0xd0,ALT+64)
        if c.private==2:put(m,home+4,0xabcd0001)
        if c.private==3:put(m,frame+0xcc,ALT+128)
    if t==BUILD and c.mutation&2:
        for off,v in ((0x34,-7.5),(0x38,2.25),(0x3c,-3.),(0x4c,4.),(0x50,-5.),(0x54,.125)):
            put(m,ACTOR+off,bits(v))
        put(m,ACTOR+0x114,c.motion)
    if t==POINT and c.mutation&4:
        put(m,ACTOR+0x2c,bits(3.25));put(m,ACTOR+0x34,bits(42.))
        if c.redirect:put(m,frame+0xd0,ALT+64+16*n)

def matrix_values(c):
    rows=((1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.),(.5,1.,-2.,0.,-1.,.25,2.,0.,3.,-.5,1.,0.,4.,-5.,6.,1.))
    return tuple(bits(v)for v in rows[c.pattern&1])

def trig(t,x,c):
    vals=(bits(.25),bits(-.5),bits(.75),bits(1.))
    return vals[((x>>17)+(t==COS)+c.pattern)&3]

def comparison(a,b,csr):
    x,y=floating(a),floating(b);unordered=math.isnan(x)or math.isnan(y)
    take=not unordered and x<y
    csr=(csr&~(0x3f000|0x800000))|(0x800000 if take else 0)|(0x10040 if unordered else 0)
    return take,csr

def snapshot(m):return tuple(m[ACTOR+i]for i in range(512)),tuple(m[BUFFER+i]for i in range(320)),tuple(m[ALT+i]for i in range(320))

class Reference:
    def __init__(self,m,c,home=None):
        self.m=dict(m);self.c=c;self.home=STACK+c.phase if home is None else home;self.csr=c.rm;self.ops=[];self.calls=[];self.snapshots=[];self.value=0
    def call(self,t,a):self.calls.append((t,tuple(map(U,a))));self.snapshots.append(snapshot(self.m))
    def calc(self,a,b,fn):
        self.ops.append((fn,a,b,self.csr));v,flags=q.arithmetic(a,b,fn,self.csr&3);self.csr=(self.csr&~0x3f000)|flags;return v
    def convert(self,a):
        self.ops.append((13,a,0,self.csr));v,flags=q.trunc(a);self.csr=(self.csr&~0x3f000)|flags;return v
    def matrix(self,p,angles):
        c=self.c;mul=lambda a,b:self.calc(a,b,2);add=lambda a,b:self.calc(a,b,0);sub=lambda a,b:self.calc(a,b,1)
        a=mul(angles[0],constant);self.call(SIN,(a,));sx=trig(SIN,a,c);self.call(COS,(a,));cx=trig(COS,a,c)
        a=mul(angles[1],constant);self.call(SIN,(a,));sy=trig(SIN,a,c);self.call(COS,(a,));cy=trig(COS,a,c)
        a=mul(angles[2],constant);self.call(SIN,(a,));sz=trig(SIN,a,c);self.call(COS,(a,));cz=trig(COS,a,c)
        # These scalar equations are independently written; preserve the retail
        # operation sequence so incoming FCSR and every intermediate are checked.
        out=[0]*16;out[0]=mul(sy,sz);out[2]=cy^0x80000000
        out[1]=mul(sy,cz);x=mul(cx,cy);a=mul(x,sz);b=mul(sx,cz);out[4]=sub(a,b)
        a=mul(x,cz);b=mul(sx,sz);out[5]=add(a,b);out[6]=mul(cx,sy)
        x=mul(sx,cy);a=mul(x,sz);b=mul(cx,cz);out[8]=add(a,b)
        a=mul(x,cz);b=mul(cx,sz);out[9]=sub(a,b);out[10]=mul(sx,sy);out[15]=bits(1.)
        for i,v in enumerate(out):put(self.m,p+4*i,v)
    def point(self,a):
        m=self.m;p,x,y,z=a[:4];out=[]
        for i in range(3):
            one=self.calc(read(m,p+4*i),x,2);two=self.calc(read(m,p+16+4*i),y,2);three=self.calc(read(m,p+32+4*i),z,2)
            one=self.calc(one,two,0);three=self.calc(three,read(m,p+48+4*i),0);out.append(self.calc(one,three,0))
        for p,v in zip(a[4:],out):put(m,p,v)
    def run(self):
        m=self.m;c=self.c;h=self.home;f=h-216;cur=f+0xd0;first=f+0xcc;fresh=f+0x5a;mat=f+0x8c;corners=f+0x5c
        put(m,h+4,U(c.view));self.call(BACKEND,(ACTOR+0x100,U(half(c.view)),64,cur,fresh))
        if c.connected&4:
            p=read(m,q.slot(c));m[fresh]=0
            if not p:
                self.call(ALLOC,(128,1,2,1));p=BUFFER if c.success else 0;put(m,q.slot(c),p)
                if p:m[fresh]=1
            answer=U(p+(0 if c.page else 64))if p else 0
        else:m[fresh]=c.fresh;answer=output(c)if c.success else 0
        put(m,cur,answer)
        if not c.connected&4:effect(m,c,BACKEND,0,h)
        put(m,first,read(m,cur))
        if not read(m,cur):return self
        if m[fresh]:
            slot=q.slot(c) # signed view is retained in a saved register
            for i in range(2):
                dst=U(read(m,slot)+64*i);src=ACTOR+0xc0;self.call(COPY,(dst,src,64))
                for j in range(64):m[U(dst+j)]=m[U(src+j)]
                if not c.connected&1:effect(m,c,COPY,i+1,h)
        for i,(sx,sy)in enumerate(((0,0),(1,0),(1,1),(0,1))):
            put(m,corners+12*i,read(m,ACTOR+0x2c)^(sx<<31));put(m,corners+12*i+4,read(m,ACTOR+0x30)^(sy<<31));put(m,corners+12*i+8,0)
        angles=tuple(read(m,ACTOR+off)for off in(0x40,0x44,0x48));self.call(BUILD,(mat,*angles))
        if c.connected&8:self.matrix(mat,angles)
        else:
            for i,v in enumerate(matrix_values(c)):put(m,mat+4*i,v)
            effect(m,c,BUILD,0,h)
        for i in range(3):put(m,mat+48+4*i,read(m,ACTOR+0x34+4*i))
        value=read(m,ACTOR+0x114);self.ops.append((60,value,0,self.csr));negative,self.csr=comparison(value,0,self.csr)
        if negative:
            for i in range(3):put(m,mat+48+4*i,self.calc(read(m,mat+48+4*i),read(m,ACTOR+0x4c+4*i),0))
        for i in range(4):
            p=corners+12*i;a=(mat,read(m,p),read(m,p+4),0,p,p+4,p+8);self.call(POINT,a)
            if c.connected&2:self.point(a)
            else:
                for j,v in enumerate(c.outputs):put(m,p+4*j,v)
                effect(m,c,POINT,i+1,h)
            for j in range(3):put(m,read(m,cur)+2*j,self.convert(read(m,p+4*j))&65535,2)
            put(m,read(m,cur)+6,0,2);put(m,cur,U(read(m,cur)+16))
        self.value=read(m,first);return self

def helpers(c):
    code=q.helpers(c)
    for bit,t,name in((2,POINT,'original-func_150A7960.bin'),(8,BUILD,'original-func_150A8050.bin')):
        if c.connected&bit:
            data=(O/name).read_bytes();code.update(zip(range(t,t+len(data),4),struct.unpack('>%dI'%(len(data)//4),data)))
    return code

class Machine(q.Machine):
    def __init__(self,w,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.snapshots=[];self.points=0;code=helpers(c);code.update(connected or{})
        super().__init__(w,c,memory=fixture(c)if memory is None else memory,entry=entry,arguments=(ACTOR,U(c.view))if arguments is None else arguments,connected=code)
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==60:
            a,b=self.f[w>>11&31],self.f[w>>16&31];self.fp_operations.append((60,a,b,self.fcsr));self.condition,self.fcsr=comparison(a,b,self.fcsr)
        else:super().execute(w)
    def record_call(self,t):
        counts={BACKEND:5,COPY:3,ALLOC:4,BUILD:4,POINT:7}
        a=(self.f[12],)if t in(SIN,COS)else tuple(map(U,self.arguments(counts[t])))
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.snapshots.append(snapshot(self.memory))
        if t==BACKEND:self.cursor_slot,self.fresh_slot=a[3:]
        if t==POINT:self.points+=1
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];value=0;fvalue=None
        if t in(SIN,COS):
            # Matrix builder uses its known leaf-trig protocol, with saved A0
            # inside its frame+8. A generic O32 home writer is not that provider.
            self.f[0]=trig(t,a[0],c);return
        if t==BACKEND:
            self.put(a[3],output(c)if c.success else 0,4);self.put(a[4],c.fresh,1);effect(self.memory,c,t,0,self.home)
        elif t==COPY:
            for i in range(a[2]):self.memory[U(a[0]+i)]=self.memory[U(a[1]+i)]
            self.copies+=1;effect(self.memory,c,t,self.copies,self.home);value=a[0]
        elif t==ALLOC:value=BUFFER if c.success else 0
        elif t==BUILD:
            for i,v in enumerate(matrix_values(c)):self.put(a[0]+4*i,v,4)
            effect(self.memory,c,t,0,self.home)
        elif t==POINT:
            for p,v in zip(a[4:],c.outputs):self.put(p,v,4)
            effect(self.memory,c,t,self.points,self.home)
        else:assert t in(SIN,COS);fvalue=trig(t,a[0],c)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if fvalue is not None:self.f[0]=fvalue

def streams():
    original=tuple(struct.unpack('>151I',(O/'original-target.bin').read_bytes()))
    return original,tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS))
def observation(m):return q.public(m.memory,m.c),m.calls,m.snapshots,m.fp_operations,m.fcsr,m.r[2]
def expected(r):return q.public(r.m,r.c),r.calls,r.snapshots,r.ops,r.csr,r.value
def state(m):return m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.snapshots,m.fp_operations,m.trace,m.current_pc,m.delay_of,m.condition
def check(w,c):
    m=Machine(w,c);r=Reference(m.initial,c).run();m.run();a=observation(m);b=expected(r)
    assert a==b,dict(case=str(c),components=[x==y for x,y in zip(a,b)],call_diff=[(i,x,y)for i,(x,y)in enumerate(zip(m.calls,r.calls))if x!=y],fp_diff=[(i,x,y)for i,(x,y)in enumerate(zip(m.fp_operations,r.ops))if x!=y][:3])
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    return m
def cases():
    rows=[Case(view=v,fresh=f,success=s,rm=rm,motion=motion,pattern=rm&1)for v,f,s,rm,motion in itertools.product((0,3,0xffff,0x12340002),(0,1,255),(0,1),range(4),(bits(-1.),0,0x80000000,bits(1.)))]
    rows += [Case(view=v,mutation=e,redirect=d,private=p,alias=a,rm=rm,phase=8)for v,e,d,p,a,rm in itertools.product((0,0x8000,0x7fff),(0,1,2,4,7),(0,1),(0,1,2,3),(0,1,2,3),(0,3))]
    rows += [Case(view=3,fresh=f,success=s,page=p,connected=mask,rm=rm,pattern=rm&1)for mask,f,s,p,rm in itertools.product((1,2,4,5,7,8,10,15),(0,1),(0,1),(0,1),range(4))]
    rows += [Case(fresh=i,seed=i,rm=i&3)for i in range(256)]
    rows += [Case(width=v,outputs=(v,v,v),fresh=0,rm=rm)for v,rm in itertools.product((0,0x80000000,1,0x80000001,0x007fffff,0x7f7fffff,0xff7fffff),range(4))]
    return rows
def main():
    dest=O/'guest-v15.json';assert not dest.exists();programs=streams();assert programs[0]==programs[2]
    rows=cases();coverage=set();helper_seen=set()
    for c in rows:
        ms=[check(w,c)for w in programs]
        assert observation(ms[0])==observation(ms[1])and ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace,(c,'raw memory/access order')
        assert state(ms[0])==state(ms[2]),(c,'padded complete literal state')
        coverage|=set(ms[0].visits)&set(range(ENTRY,ENTRY+604,4));helper_seen|=set(ms[0].visits)
    assert len(coverage)==151
    # The root always supplies a fresh-byte pointer. Exercise the helper's
    # optional-NULL fallback separately; this word is not root-path coverage.
    backend_words=struct.unpack('>52I',(O/'original-func_151D5D60.bin').read_bytes())
    backend_cases=0
    for fresh,success,page in itertools.product((0,1),(0,1),(0,1)):
        c=Case(fresh=fresh,success=success,page=page,connected=4)
        m=Machine(backend_words,c,entry=BACKEND,arguments=(ACTOR+0x100,0,64,STACK+128))
        put(m.memory,STACK+16,0);m.run();p=BUFFER if success else 0
        assert read(m.memory,STACK+128)==(p+(0 if page else 64)if p else 0)
        want=fixture(c);put(want,q.slot(c),p);assert q.public(m.memory,c)==q.public(want,c)
        helper_seen|=set(m.visits);backend_cases+=1
    for t,n in ((BACKEND,52),(COPY,11),(POINT,40),(BUILD,83)):assert set(range(t,t+4*n,4))<=helper_seen,(hex(t),'helper coverage')
    cuts=0
    for c in (Case(success=0),Case(fresh=0),Case(mutation=7,redirect=1),Case(connected=15)):
        full=Machine(programs[0],c).run()
        for cut in range(full.all_accesses):
            ms=[]
            for w in programs:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except q.AccessBoundary:ms.append(m)
                else:raise AssertionError('Missing access boundary')
            assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and ms[0].calls==ms[1].calls and ms[0].fp_operations==ms[1].fp_operations and ms[0].fcsr==ms[1].fcsr
            assert state(ms[0])==state(ms[2]);cuts+=1
    report=dict(passed=True,cases=len(rows),executions=len(rows)*3,root_words_visited=151,helper_words_visited=dict(buffer=52,copy=11,point=40,matrix=83),optional_NULL_fresh_helper_cases_separate=backend_cases,trig_providers_bounded=True,all_four_RM=True,fresh_byte_domain=256,independent_public_memory_calls_snapshots_FP_FCSR_return_equal=True,raw_same_final_memory_and_ordered_accesses=True,padded_complete_literal_private_and_fault_states_equal=True,fault_prefixes=cuts,fault_executions=cuts*3,portable_C_fault_or_R4300_hardware_acceptance=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
