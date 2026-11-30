from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
"""Independent ordered quad effects and SDK ABI, preserving literal private state."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from pathlib import Path
from tools.experiments import game_actor_quad_vertices_150ae36c_compile as build
from tools.experiments.game_actor_quad_vertices_150ae36c_owner import bound
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=build.O;R=build.R;ENTRY=0x150ae36c;BUILD=0x15142914;TRANSFORM=0x150a7960;TABLEX=0x800dd1d8;TABLEZ=0x800dd1e8;CONTEXT=0x50000;ALTCONTEXT=0x51000
ACTOR=q.ACTOR;BUFFER=q.BUFFER;ALT=q.ALT;STACK=q.STACK;BACKEND=q.BACKEND;COPY=q.COPY;ALLOC=q.ALLOC
u32=q.u32;half=q.half;bits=q.bits;floating=q.floating;FIELDS=(6,7,8,9,10,14,15,16)
@dataclass(frozen=True)
class Case(q.Case):
    outputs:tuple=(bits(10.5),bits(-12.25),bits(3.75))
    pattern:int=0

def output(c):return ACTOR if c.alias==3 else q.output(c)
def slot(c,view=None):return q.slot(c,view)
def public(m,c):return q.public(m,c)
def matrix_values(c):
    rows=((1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.),(.5,1.,-2.,0.,-1.,.25,2.,0.,3.,-.5,1.,0.,4.,-5.,6.,1.))
    return tuple(bits(x)for x in rows[c.pattern&1])
def fixture(c):
    m=q.fixture(c)
    for base,n in((CONTEXT,128),(ALTCONTEXT,128)):
        for i in range(n):assert base+i not in m;m[base+i]=(i*29+c.seed*11+90)&255
    put(m,ACTOR+0x160,CONTEXT)
    for base,delta in((CONTEXT,0),(ALTCONTEXT,1)):
        for i,j in enumerate(FIELDS):put(m,base+j*4,bits((i+1+delta)*.25))
    for v in{half(c.view),1}:
        put(m,u32(TABLEX+4*v),c.axisX);put(m,u32(TABLEZ+4*v),c.axisZ)
    return m
def effect(m,c,stage,number,home):
    frame=home-168
    if stage==BACKEND and c.private==1:put(m,home+4,0xabcd0001)
    if stage==COPY and number==1:
        if c.mutation&1:
            put(m,slot(c,half(read(m,home+4))),ALT);put(m,ACTOR+0x160,ALTCONTEXT);put(m,ACTOR+0x2c,bits(-4.75))
        if c.redirect:put(m,frame+0xa4,ALT+64)
        if c.private==2:put(m,home+4,0xabcd0001)
        if c.private==3:put(m,frame+0xa0,ALT+128)
    if stage==BUILD and c.mutation&2:
        for off,v in((0x34,-7.5),(0x38,2.25),(0x3c,-3.),(0x2c,4.),(0x30,-5.)):put(m,ACTOR+off,bits(v))
        put(m,u32(TABLEX+4*half(read(m,home+4))),bits(-.5));put(m,u32(TABLEZ+4*half(read(m,home+4))),bits(1.25))
    if stage==TRANSFORM and c.mutation&4:
        put(m,ACTOR+0x2c,bits(3.25));put(m,ACTOR+0x30,bits(-2.5));put(m,u32(TABLEX+4*half(read(m,home+4))),bits(.75));put(m,u32(TABLEZ+4*half(read(m,home+4))),bits(-1.5))

class Semantics:
    def __init__(self,initial,c,home=None):self.m=dict(initial);self.c=c;self.home=STACK+c.phase if home is None else home;self.calls=[];self.ops=[];self.csr=c.rm;self.value=0
    def calc(self,a,b,fn):
        self.ops.append((fn,a,b,self.csr));v,flags=q.arithmetic(a,b,fn,self.csr&3);self.csr=(self.csr&~0x3f000)|flags;return v
    def convert(self,a):
        self.ops.append((13,a,0,self.csr));v,flags=q.trunc(a);self.csr=(self.csr&~0x3f000)|flags;return v
    def run(self):
        m=self.m;c=self.c;home=self.home;frame=home-168;cur=frame+0xa4;first=frame+0xa0;fresh=frame+0x43;matrix=frame+0x44;point=frame+0x8c
        put(m,home+4,u32(c.view));self.calls.append((BACKEND,(ACTOR+0x100,u32(half(c.view)),64,cur,fresh)))
        if c.connected&4:
            p=read(m,slot(c));m[fresh]=0
            if not p:
                self.calls.append((ALLOC,(128,1,2,1)));p=BUFFER if c.success else 0;put(m,slot(c),p)
                if p:m[fresh]=1
            answer=u32(p+(0 if c.page else 64))if p else 0
        else:m[fresh]=c.fresh;answer=output(c)if c.success else 0
        put(m,cur,answer);effect(m,c,BACKEND,0,home);put(m,first,read(m,cur))
        if not read(m,cur):return self
        if m[fresh]:
            address=slot(c,half(read(m,home+4)))
            for i in range(2):
                dest=u32(read(m,address)+i*64);self.calls.append((COPY,(dest,ACTOR+0xc0,64)))
                for j in range(64):m[u32(dest+j)]=m[u32(ACTOR+0xc0+j)]
                effect(m,c,COPY,i+1,home)
        ctx=read(m,ACTOR+0x160);self.calls.append((BUILD,(matrix,*[read(m,ctx+4*i)for i in FIELDS])))
        for i,v in enumerate(matrix_values(c)):put(m,matrix+4*i,v)
        effect(m,c,BUILD,0,home)
        args=(matrix,*[read(m,ACTOR+off)for off in(0x34,0x38,0x3c)],point,point+4,point+8);self.calls.append((TRANSFORM,args))
        coords=c.outputs
        if c.connected&2:
            values=[read(m,matrix+4*i)for i in range(16)];x,y,z=args[1:4];coords=[]
            for i in range(3):
                # The retail transform's row equations are verified separately
                # against its connected 40-word instruction stream.
                a=self.calc(values[i],x,2);b=self.calc(values[i+4],y,2);d=self.calc(values[i+8],z,2);a=self.calc(a,b,0);d=self.calc(d,values[i+12],0);coords.append(self.calc(a,d,0))
        for i,v in enumerate(coords):put(m,point+4*i,v)
        effect(m,c,TRANSFORM,0,home)
        view=half(read(m,home+4));width=read(m,ACTOR+0x2c);side=self.calc(read(m,u32(TABLEZ+4*view)),width,2);forward=self.calc(read(m,u32(TABLEX+4*view)),width,2)
        for off in(6,0x16,0x26,0x36):put(m,u32(read(m,cur)+off),0,2)
        def pair(right,left,v):
            n=self.convert(v)&65535;put(m,u32(read(m,cur)+right),n,2);put(m,u32(read(m,cur)+left),n,2)
        pair(0x30,0,self.calc(read(m,point),side,0));pair(0x12,2,read(m,point+4));pair(0x34,4,self.calc(read(m,point+8),forward,1));pair(0x20,0x10,self.calc(read(m,point),side,1));pair(0x32,0x22,self.calc(read(m,ACTOR+0x30),read(m,point+4),0));pair(0x24,0x14,self.calc(read(m,point+8),forward,0));self.value=read(m,first);return self

@lru_cache(maxsize=1)
def rom():return(R/'conker/conker.us.bin').read_bytes()
def helpers(c):
    result={}
    if c.connected&2:
        result.update(zip(range(TRANSFORM,TRANSFORM+160,4),struct.unpack_from('>40I',rom(),0xd4e10)))
    return result
class Machine(q.Machine):
    def __init__(self,w,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        code=helpers(c);code.update(connected or{});super().__init__(w,c,memory=fixture(c)if memory is None else memory,entry=entry,arguments=(ACTOR,u32(c.view))if arguments is None else arguments,connected=code)
    def record_call(self,t):
        counts={BACKEND:5,COPY:3,ALLOC:4,BUILD:9,TRANSFORM:7};assert t in counts,hex(t);a=tuple(map(u32,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==BACKEND:self.cursor_slot,self.fresh_slot=a[3:]
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];value=0
        if t==BACKEND:self.put(a[3],output(c)if c.success else 0,4);self.put(a[4],c.fresh,1);effect(self.memory,c,t,0,self.home)
        elif t==COPY:
            for i in range(a[2]):self.memory[u32(a[0]+i)]=self.memory[u32(a[1]+i)]
            self.copies+=1;effect(self.memory,c,t,self.copies,self.home);value=a[0]
        elif t==ALLOC:value=BUFFER if c.success else 0
        elif t==BUILD:
            for i,v in enumerate(matrix_values(c)):self.put(a[0]+4*i,v,4)
            effect(self.memory,c,t,0,self.home)
        else:
            assert t==TRANSFORM
            for p,v in zip(a[4:],c.outputs):self.put(p,v,4)
            effect(self.memory,c,t,0,self.home)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(value)

def streams():
    w=[list(struct.unpack('>144I',(O/'original-function.bin').read_bytes()))]
    for n in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):w.append(list(struct.unpack('>144I',bound(O/n,'func_150AE36C'))))
    assert all(x==w[0]for x in w);return w
def cases():
    rows=[Case(view=v,fresh=f,success=s,mutation=mutation,rm=rm,pattern=(v+f)&1,phase=phase)for v,f,s,mutation,rm,phase in itertools.product((0,3,0xffff,0x12340002),(0,1,255),(0,1),(0,1,2,4,7),range(4),(0,8))]
    rows +=[Case(view=v,private=p,alias=a,redirect=d,phase=8,rm=rm)for v,p,a,d,rm in itertools.product((0,0x8000,0x7fff),range(4),range(4),(0,1),range(4))]
    rows +=[Case(fresh=f,success=s,connected=mode,page=page,view=3,rm=rm)for f,s,mode,page,rm in itertools.product((0,1),(0,1),(1,4,5),(0,1),range(4))]
    for value,field in itertools.product((0,0x80000000,1,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc54321),range(5)):
        kw={('width','height','axisX','axisZ')[field]:value}if field<4 else dict(outputs=(value,value,value));rows.append(Case(**kw))
    rows +=[Case(seed=i)for i in range(256)];return rows
def observed(m):return public(m.memory,m.c),m.calls,m.fp_operations,m.fcsr,m.r[2]
def expected(model):return public(model.m,model.c),model.calls,model.ops,model.csr,model.value
def saved(m):return all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
def check(w,c):
    m=Machine(w,c);model=Semantics(m.initial,c).run();m.run();assert observed(m)==expected(model),dict(case=str(c),components=[a==b for a,b in zip(observed(m),expected(model))],actual_calls=m.calls,want_calls=model.calls,actual_FP=m.fp_operations,want_FP=model.ops);assert saved(m);return m
def main():
    target_packet.prepare()
    words=streams();seen=set();count=0
    for c in cases():
        machines=[check(w,c)for w in words];assert all(q.state(m)==q.state(machines[0])for m in machines);seen.update(machines[0].visits);count+=1
    missing=sorted(set(range(144))-{(p-ENTRY)//4 for p in seen if ENTRY<=p<ENTRY+576});assert not missing,missing
    prefixes=0
    for c in(Case(success=0),Case(),Case(mutation=7,redirect=1),Case(private=3),Case(connected=5)):
        full=Machine(words[0],c).run()
        for cut in range(full.all_accesses+1):
            machines=[];outcomes=[]
            for w in words[:3]:
                machine=Machine(w,c);machine.cut=cut
                try:machine.run();outcomes.append('completed')
                except AccessBoundary:outcomes.append('access-cut')
                machines.append(machine)
            assert len(set(outcomes))==1 and all(q.state(m)==q.state(machines[0])for m in machines);prefixes+=1
    controls=[]
    for label,index,new,c in[('wrong-allocation-size',9,0x24060020,Case()),('copy-page',30,0x24840030,Case()),('first-flag',74,0xa5a00004,Case()),('wrong-context-field',44,words[0][44]^4,Case()),('wrong-position-argument',55,words[0][55]^4,Case()),('wrong-first-x-destination',90,words[0][90]^2,Case()),('wrong-upper-y-sign',122,words[0][122]^1,Case()),('return-current-buffer',138,0x8fa200a4,Case(redirect=1))]:
        bad=words[0][:];assert bad[index]!=new;bad[index]=new;failed=False
        try:check(bad,c)
        except(AssertionError,KeyError)as error:assert 'opcode'not in str(error).lower();failed=True
        assert failed,label;controls.append(label)
    report=dict(cases=count,executions=count*4,all144_words_executed=True,all_four_literal_streams_full_private_state_equal=True,independent_public_calls_FP_FCSR_pointer_reference=True,all_four_rounding_modes=True,access_cut_triplets=prefixes,effective_instruction_controls=controls,actual52word_backend_and11word_copy_connected=True,matrix_builder_and_transform_typed_opaque=True,guest_private_home_and_overlap_cases_not_portable_C=True,reference_private_stack_and_hardware_FCSR_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
