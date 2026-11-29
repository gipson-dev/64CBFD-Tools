"""Complete constructor, real wrappers/copy, independent initialized-byte model.

All 124 bytes are checked physically in MIPS, including 12 unwritten bytes.
Portable C qualification intentionally observes only the 112 initialized bytes.
"""
from dataclasses import dataclass
from pathlib import Path
from tools.experiments import game_template_instance_150121c0_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_template_instance_150121c0_programs import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=lambda x:x&0xffffffff
COORDS=0x80096550;MATRIX=0x80089470;OUTPUT=0x50000;LEAF=0x60000
PREP=0x1510f800;LOOKUP=0x1510fd20;CREATE=0x15132a4c;CORE=0x1513264c;SELECT=0x150a49f4;COPY=0x10022ec0;PARENT=0x150097cc;FIRST=0x151615f8
HOLES=set(range(0x59,0x5c))|{0x69,0x6b,0x71}|set(range(0x76,0x7c))
INITIALIZED=[i for i in range(124)if i not in HOLES];assert len(INITIALIZED)==112
@dataclass(frozen=True)
class Case:
    word:int=0x87654321;x:int=0x414c0000;z:int=0xc1b60000;outcome:int=1;mutate:int=0;phase:int=0;seed:int=0;rm:int=0;connected:bool=False;leaf:int=LEAF
def trunc(bits):
    value=struct.unpack('>f',struct.pack('>I',bits))[0]
    assert -2147483648<=value<2147483648
    return U(int(value))
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*11+165)&255 for i in range(-1024,256)}
    for p,n in[(OUTPUT,512),(MATRIX,64),(COORDS,12)]:m.update({p+i:(i*29+c.seed*7+90)&255 for i in range(n)})
    put(m,COORDS,0x3f800000);put(m,COORDS+8,0xbf800000);return m
def public(m):return {p:m[p]for a,n in[(OUTPUT,512),(MATRIX,64),(COORDS,12)]for p in range(a,a+n)}
def data(m,p,n):return bytes(m[p+i]for i in range(n))
def initialized(c):
    b=bytearray(124)
    for off in(0,4,8,12,28,32,36):struct.pack_into('>I',b,off,0x3f800000)
    struct.pack_into('>IHH',b,0x50,0xc0500,300,33);struct.pack_into('>I',b,0x5c,c.leaf)
    for off,value in[(0x60,255),(0x62,6),(0x68,3)]:b[off]=value
    struct.pack_into('>HH',b,0x72,1,255);return bytes(b)
def reference(initial,c,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home;desc=home-184+0x38;payload=desc-4
    put(m,payload,c.word);b=initialized(c)
    for i in INITIALIZED:m[desc+i]=b[i]
    put(m,COORDS,c.x);put(m,COORDS+8,c.z)
    calls=[(PREP,(0,))]
    if c.connected:calls.append((SELECT,(0,)))
    calls.extend([(LOOKUP,(trunc(c.x),trunc(c.z))),(CREATE,(desc,0,0,4,255,1))])
    if c.connected:calls.append((CORE,(desc,0,0,0,4,255,1)))
    if c.outcome:
        for i in range(124):m[OUTPUT+0x10+i]=m[desc+i]
        copies=[(OUTPUT+0x170,payload,4),(OUTPUT+0x90,MATRIX,64),(OUTPUT+0xd0,MATRIX,64)]
        for j,(dst,src,n)in enumerate(copies):
            calls.append((COPY,(dst,src,n)))
            if c.mutate and j==2:
                for i in range(64):m[MATRIX+i]^=0x55
            packet=data(m,src,n)
            for i,v in enumerate(packet):m[dst+i]=v
    return public(m),calls,data(m,desc,124)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None,home=None):
        self.c=c;self.observed=[];self.fp=[];self.copy_count=0;self.target_entry_home=STACK+c.phase if home is None else home
        code={}if connected is None else dict(connected)
        if c.connected:
            for fn,p in [('func_1510F800',PREP),('func_15132A4C',CREATE),('memcpy',COPY)]:
                name=fn+'-original.bin'if fn!='memcpy'else'memcpy-original.bin';b=(O/name).read_bytes();code.update(zip(range(p,p+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(c.word,)if arguments is None else arguments,connected=code)
        self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==13:
            src,dst=w>>11&31,w>>6&31;a=self.f[src];self.f[dst]=trunc(a);self.fp.append(a);self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        counts={PREP:1,SELECT:1,LOOKUP:2,CREATE:6,CORE:7,COPY:3,ENTRY:1,FIRST:6};assert t in counts,hex(t)
        a=tuple(self.arguments(counts[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==CREATE:self.observed.append(data(self.memory,a[0],124))
        if t==COPY:
            self.copy_count+=1
            if self.c.mutate and self.copy_count==3:
                for i in range(64):self.memory[MATRIX+i]^=0x55
    def hook(self,t):
        c=self.c;a=self.calls[-1][1]
        if t in(PREP,SELECT):
            assert a==(0,);put(self.memory,COORDS,c.x);put(self.memory,COORDS+8,c.z);value=0
        elif t==LOOKUP:assert a==(trunc(c.x),trunc(c.z));value=c.leaf
        elif t in(CREATE,CORE):
            assert a[1:]==((0,0,4,255,1)if t==CREATE else(0,0,0,4,255,1));value=OUTPUT if c.outcome else 0
            if value:
                for i in range(124):self.memory[OUTPUT+0x10+i]=self.memory[a[0]+i]
            if c.mutate:
                # A guest-only home mutation cannot affect the local word snapshot.
                put(self.memory,self.target_entry_home,0xdeadbeef)
        elif t==COPY:
            dst,src,n=a;assert n in(4,64);packet=data(self.memory,src,n)
            for i,v in enumerate(packet):self.memory[dst+i]=v
            value=dst
        elif t==FIRST:value=c.word
        else:raise AssertionError(hex(t))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0x3f000000+i for i in range(20)];self.r[2]=U(value);self.hi,self.lo=0xa5000010,0xa5000011
def check(words,c):
    m=Oracle(words,c).run();expected,calls,descriptor=reference(m.initial,c)
    assert(public(m.memory),m.calls,m.observed)==(expected,calls,[descriptor]),c
    assert m.fp==[c.x,c.z]and all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.observed,m.fp)
def cases():
    coords=[(0,0x80000000),(0x3fc00000,0xbfc00000),(0x4effffff,0xcf000000),(1,0x80000001),(0x46ffff80,0xc6ffff80)]
    for j,(outcome,mutate,phase,rm,word,pair,connected)in enumerate(itertools.product((0,1),(0,1),(0,8),range(4),(0,0x80000000,0xffffffff),coords,(False,True))):
        if connected and mutate:continue
        yield Case(word=word,x=pair[0],z=pair[1],outcome=outcome,mutate=mutate,phase=phase,rm=rm,seed=j%251,connected=connected,leaf=LEAF if j&1 else 0)
def main():
    target_packet.prepare()
    ws=streams();seen=set();helper_seen=set();count=0
    for c in cases():
        ms=[check(w,c)for w in ws];assert state(ms[0])==state(ms[1])==state(ms[2]),c
        seen|=set(ms[0].visits)&set(range(ENTRY,ENTRY+420,4));helper_seen|=set(ms[0].visits)-set(range(ENTRY,ENTRY+420,4));count+=1
    assert len(seen)==105
    cuts=0
    for c in [Case(),Case(outcome=0),Case(mutate=1)]:
        m=check(ws[0],c)
        for cut in range(m.all_accesses):
            ms=[]
            for w in ws:
                q=Oracle(w,c);q.cut=cut
                try:q.run();raise AssertionError('missed access boundary')
                except AccessBoundary:ms.append(q)
            assert state(ms[0])==state(ms[1])==state(ms[2]);cuts+=1
    controls=[]
    for name,index,value in [('flags',33,ws[0][33]^4),('duration',11,0x240f012d),('payload-source',82,0x27a500b8),('matrix-stride',88,0x0010c1c0),('loop-count',96,0x2b210001)]:
        w=list(ws[0]);w[index]=value
        try:check(w,Case())
        except(AssertionError,KeyError):controls.append(name)
        else:raise AssertionError(('ineffective control',name))
    # Complete original direct parent, including both allocation outcomes.
    parents=0;parent=struct.unpack('>19I',(O/'func_150097CC-original.bin').read_bytes())
    for c in [Case(),Case(outcome=0),Case(word=0),Case(mutate=1)]:
        states=[]
        for words in ws:
            code=dict(zip(range(ENTRY,ENTRY+420,4),words));m=Oracle(parent,c,entry=PARENT,connected=code,arguments=(0x12345678,0x9abcdef0),home=STACK+c.phase-32).run()
            if c.word:
                expected,calls,descriptor=reference(m.initial,c,home=STACK+c.phase-32);assert public(m.memory)==expected and m.calls[1:]==[(ENTRY,(c.word,))]+calls
            else:assert public(m.memory)==public(m.initial)and len(m.calls)==1
            states.append(state(m));parents+=1
        assert states[0]==states[1]==states[2]
    q=dict(cases=count,executions=count*3,parent_executions=parents,reachable_body_words=105,connected_helper_words=len(helper_seen),physical_descriptor_bytes=124,initialized_bytes=112,unwritten_bytes=12,all_memory_accesses_and_full_final_states_equal=True,access_cut_triples=cuts,effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
