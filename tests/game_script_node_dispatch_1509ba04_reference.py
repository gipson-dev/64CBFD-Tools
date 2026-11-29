"""Integer guest execution with bounded helper contracts and real unlink/reset.

The two changed instructions are pointwise identical untrapped additions.
No frame mapping, ignored private bytes, MMU or hardware acceptance is used.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
import csv,hashlib,itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_script_node_dispatch_1509ba04_programs import ENTRY, RESET, FINALIZE, HANDLER, SYMBOLS, streams
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff
META=SYMBOLS['D_800D2F48'];DIRTY=SYMBOLS['D_800D2E69'];BP=SYMBOLS['D_800D2E4C']
STATE=SYMBOLS['D_800D2E70'];TICK=SYMBOLS['D_800BE9F0'];CONTEXT=SYMBOLS['D_8003C8E0']
NODES=0x60000;MAPS=(0x70000,0x70100);FREE=0x10004074;PROVIDER=0x1509bfb0;RESET_FLAGS=0x800d2e68
class AccessBoundary(Exception):pass
class SparseFault(Exception):pass
@dataclass(frozen=True)
class Case:
    count:int=4;force:int=0;dirty:int=0;pattern:int=0;active:int=0;effects:int=0
    tick:int=7;stamp:int=7;key:int=3;alias:int=0;phase:int=0;seed:int=0;connected:bool=False;fcsr:int=0
def base(c):return STATE+32 if c.alias==2 else NODES
def node(c,i):return base(c)+i*32
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for p,n in((STATE-16,1088),(NODES-16,352),(MAPS[0],512),(TICK-4,12),(CONTEXT-4,12),(BP-4,12)):
        m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for k,p in enumerate(MAPS):
        for j in range(128):m[p+j]=(0,255,0x55,0xaa)[(c.active+k)%4]
    for j in range(10):
        a=node(c,j);key=(c.key+j*17)%1024
        flags=(0,0x8000,0x1000,0x9000,0x400,0x8400,0x1400,0x9400)[(c.pattern+j)%8]
        put(m,a,key|flags,2);put(m,a+2,(c.stamp+j)&65535,2)
        put(m,a+24,node(c,j+1) if j+1<c.count else 0);put(m,a+28,node(c,j-1) if j else 0)
    put(m,META,c.count,2);put(m,META+4,node(c,0) if c.count else 0);put(m,META+8,node(c,c.count-1) if c.count else 0)
    ptr=MAPS[0] if c.alias not in(1,3) else STATE if c.alias==1 else h
    put(m,BP,ptr);m[DIRTY]=c.dirty;m[RESET_FLAGS]=8 if c.seed&1 else 0
    put(m,TICK,c.tick);put(m,CONTEXT,0x12345678)
    put(m,h,c.force)
    return m
def public(m,c):
    h=STACK+c.phase;q={p:v for p,v in m.items() if not h-512<=p<h+256}
    if c.alias==3 or c.effects&8:q.update({p:m[p] for p in range(h,h+128)})
    return q
def observation(m,c,t,a):
    n=a[0] if t in(FINALIZE,HANDLER,FREE) else read(m,META+4)
    valid=n and all(n+j in m for j in range(32));key=read(m,n,2)&1023 if valid else 0
    ptr=read(m,BP)
    return (read(m,META,2),read(m,META+4),read(m,META+8),m[DIRTY],ptr,read(m,TICK),read(m,CONTEXT),
            read(m,n,2) if valid else 0,read(m,n+2,2) if valid else 0,read(m,n+24) if valid else 0,
            read(m,n+28) if valid else 0,m[ptr+(key>>3)],m[STATE+key])
def effects(m,c,t,a,ordinal,home):
    if c.effects&1:
        p=MAPS[ordinal&1];put(m,BP,p)
        for j in range(128):m[p+j]=(0,255,0x55,0xaa)[ordinal%4]
    if c.effects&2 and t in(FINALIZE,FREE):
        # Freed fields may change. Only the next pointer cached before callbacks
        # is valid for the outer traversal; the poisoned link remains mapped.
        put(m,a[0],0xffff,2);put(m,a[0]+2,0xdead,2);put(m,a[0]+24,node(c,9))
    if c.effects&4:
        put(m,META,(ordinal*3)&65535,2);put(m,META+4,node(c,9));put(m,META+8,node(c,9))
    if c.effects&8:put(m,home,0 if ordinal&1 else 0xffffffff)
    if c.effects&16 and t in(RESET,PROVIDER):
        m[DIRTY]=255;put(m,META+4,node(c,9));put(m,META,0,2)
    if c.effects&32:put(m,TICK,(c.tick+ordinal)&0xffffffff)
    if c.effects&64:
        n=node(c,min(ordinal,7));put(m,n,read(m,n,2)^0x9000,2)
    if c.effects&128 and t==FREE:put(m,META,0,2)
def reference(initial,c):
    m=dict(initial);calls=[];snaps=[];ordinal=0;home=STACK+c.phase;put(m,home,c.force)
    def call(t,a):
        nonlocal ordinal
        calls.append((t,a));snaps.append(observation(m,c,t,a))
        if t in(RESET,FINALIZE) and c.connected:
            if t==RESET:
                call(PROVIDER,(2,0x2000,0x36,0 if m[RESET_FLAGS]&8 or m[read(m,BP)+15]&1 else 1,1))
            else:
                p=a[0]
                if read(m,META,2)==1:put(m,META+4,0);put(m,META+8,0)
                else:
                    if p==read(m,META+4):
                        n=read(m,p+24);put(m,META+4,n);put(m,n+28,0)
                    else:put(m,read(m,p+28)+24,read(m,p+24))
                    if p==read(m,META+8):
                        prev=read(m,p+28);put(m,META+8,prev);put(m,prev+24,0)
                    else:put(m,read(m,p+24)+28,read(m,p+28))
                call(FREE,a);put(m,META,read(m,META,2)-1,2)
        else:
            ordinal+=1;effects(m,c,t,a,ordinal,home)
    count=read(m,META,2);p=read(m,META+4)
    if m[DIRTY]:call(RESET,());m[DIRTY]=0
    for index in range(count):
        flags=read(m,p,2);key=flags&1023;bit=1<<(key&7);nextp=read(m,p+24)
        if m[read(m,BP)+(key>>3)]&bit and read(m,home)==0:
            call(FINALIZE,(p,));m[STATE+key]=3
        elif read(m,home)!=0 or flags&0x8000 or flags&0x1000 and read(m,TICK)!=read(m,p+2,2):
            put(m,CONTEXT,0x06000001);call(HANDLER,(p,3));put(m,CONTEXT,0);call(FINALIZE,(p,))
            m[STATE+key]=3 if m[read(m,BP)+(key>>3)]&bit else 0
        p=nextp
    return dict(memory=m,public=public(m,c),calls=calls,observations=snaps)
@lru_cache(maxsize=1)
def original_code():
    q=json.loads((O/'original-helpers.json').read_bytes());result={}
    for row in q:
        blob=(O/row['file']).read_bytes();assert hashlib.sha256(blob).hexdigest()==row['sha256']
        result.update(zip(range(row['entry'],row['entry']+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
    return result
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.c=c;self.home=STACK+c.phase;code={} if connected is None else dict(connected)
        if c.connected:code.update(original_code())
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,arguments=(c.force,) if arguments is None else arguments,connected=code)
        self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
        self.fcsr=c.fcsr;self.ordinal=0;self.call_observations=[]
    def access(self):
        if self.own_instruction:
            if self.all_accesses==self.cut:raise AccessBoundary
            self.all_accesses+=1
    def get(self,p,n):
        if self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('R',p,n))
        return super().get(p,n)
    def put(self,p,v,n):
        if getattr(self,'recording',False) and self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('W',p,n))
        return super().put(p,v,n)
    def execute(self,w):
        rs,rt,rd,fn=w>>21&31,w>>16&31,w>>11&31,w&63
        if w>>26==0 and fn==4:self.r[rd]=U(self.r[rt]<<(self.r[rs]&31));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        counts={RESET:0,FINALIZE:1,HANDLER:2,PROVIDER:5,FREE:1,ENTRY:1};assert t in counts,hex(t)
        a=tuple(map(U,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        self.call_observations.append(observation(self.memory,self.c,t,a))
    def hook(self,t):
        assert t in((PROVIDER,FREE,HANDLER) if self.c.connected else(RESET,FINALIZE,HANDLER))
        self.ordinal+=1;effects(self.memory,self.c,t,self.calls[-1][1],self.ordinal,self.home)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+self.ordinal*256
        self.f[:20]=[0x3f000000+j+self.ordinal*31 for j in range(20)]
        self.hi=0xa5000010+self.ordinal;self.lo=0xa5000011+self.ordinal
        self.fcsr=U(self.c.fcsr^self.ordinal*0x010001)
def state(m):
    return(m.memory,m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.trace,m.current_pc,m.delay_of,m.all_accesses)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    got=public(m.memory,c)
    assert got==want['public'],(c,'public',[(hex(p),got.get(p),want['public'].get(p))for p in got.keys()|want['public'].keys()if got.get(p)!=want['public'].get(p)][:10])
    assert m.calls==want['calls'],(c,'calls',m.calls,want['calls'])
    assert m.call_observations==want['observations'],(c,'observations',m.call_observations,want['observations'])
    assert m.r[29]==STACK+c.phase and all(m.r[i]==m.initial_gpr[i] for i in(*range(16,24),26,27,28,29,30,31)) and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    rows=[]
    for i,(count,force,dirty,pattern,active)in enumerate(itertools.product((0,1,2,4,8),(0,1,0xffffffff),(0,255),range(8),range(4))):
        rows.append(Case(count=count,force=force,dirty=dirty,pattern=pattern,active=active,effects=(0,1,2,3,4,8,16,32,64,127)[i%10],
            key=(0,1,7,8,127,128,203,204,511,1023)[i%10],tick=(0,7,65535,0xffffffff)[i%4],stamp=(0,7,65535)[i%3],phase=8*(i&1),seed=i%5,fcsr=i%4|0x800000))
    for i,(alias,effect)in enumerate(itertools.product((1,2,3),(0,1,2,4,8,16,32,64,127))):
        rows.append(Case(count=4,key=i%8,alias=alias,effects=effect,dirty=255,pattern=i%8,active=i%4,phase=8*(i&1),seed=i%5))
    return rows
def connected_cases():
    rows=[]
    for i,(count,force,dirty,pattern,active,effect)in enumerate(itertools.product((0,1,2,4,8),(0,1),(0,255),range(8),range(4),(0,1,2,8,32,64))):
        rows.append(Case(count=count,force=force,dirty=dirty,pattern=pattern,active=active,effects=effect,key=i%16,phase=8*(i&1),seed=i%5,connected=True))
    rows.append(Case(count=1,force=1,dirty=255,effects=128,connected=True))
    return rows
def main():
    target_packet.prepare()
    programs=streams();coverage=set();helper=set();counts=[]
    for connected,rows in((False,cases()),(True,connected_cases())):
        for c in rows:
            ms=[check(w,c) for w in programs]
            assert state(ms[0])==state(ms[1])==state(ms[2]),(c,'literal full machine state/trace')
            coverage|={p for p in ms[0].visits if ENTRY<=p<ENTRY+412}
            helper|={p for p in ms[0].visits if p<ENTRY or p>=ENTRY+412}
        counts.append(len(rows));print(json.dumps(dict(connected=connected,cases=len(rows))),flush=True)
    missing=[i for i in range(103)if ENTRY+4*i not in coverage];assert missing==[85],missing
    q=dict(leaf_cases=counts[0],connected_original_helper_cases=counts[1],executions=sum(counts)*3,streams=3,
        reachable_leaf_words_executed=102,unreachable_leaf_word=85,original_helper_words_executed=len(helper),
        all_public_memory_against_independent_reference=True,literal_complete_raw_original_normalized_machine_state_equal=True,
        physical_private_stack_and_ordered_accesses_included=True,callback_mutations_and_cached_next_validated=True,
        original_reset_and_unlink_executed=True,handler_provider_and_free_are_bounded_ABI_hooks=True,
        hardware_MMU_or_native_full_owner_claimed=False,matching_credit=0)
    (O/'guest.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
