from tools.experiments import game_resource_constructor_15157010_packet as target_packet
"""Independent resource-constructor contract, provider mutations and literal cuts."""
from collections import Counter
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_resource_constructor_15157010_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x15157010;STACK=q.STACK
DESC,NODE,CHILD,ALT,BUFFERS,TAIL,EXTRA=0x30000,0x80000,0x50000,0x51000,0x60000,0x70000,0x31000
LIMIT=0x80082FA0
ALLOC,COPY,SETUP,IDENT,APPLY,BUFFER,FINAL=(m.symbol_table[n]for n in ('func_15167A68','memcpy','func_1503F62C','guMtxIdentF','func_1503F5B8','func_1515D480','func_1515D440'))
COUNTS={ALLOC:6,COPY:3,SETUP:7,IDENT:1,APPLY:6,BUFFER:1,FINAL:0}
put,read,u32=q.put,q.read,q.u32
signed=lambda n:(n^0x80000000)-0x80000000

@dataclass(frozen=True)
class Case:
    flags:int=0
    success:int=1
    records:int=2
    limit:int=1
    selector:int=0x87654321
    scale:int=0x3FA00000
    value:int=0x12345678
    extra:int=0x80
    mode:int=0x123400FE
    owner:int=0xABCDEF17
    mutation:int=0
    private:int=0
    alias:int=0
    failure:int=0
    phase:int=0
    seed:int=0
    desc:int=0

def descriptor(c):return c.desc if c.desc else (DESC,NODE+0x10,NODE+0x120)[c.alias]if c.alias<3 else DESC
def attached(c):return NODE-0x360 if c.alias==3 else ALT if c.mutation==3 else CHILD
def args(c):return tuple(map(u32,(descriptor(c),c.selector,c.scale,c.records,c.value,c.extra,c.mode,c.owner)))
def fixture(c):
    mem={}
    for p,n in ((DESC,0x100),(NODE-0x360,0x600),(CHILD,0x400),(ALT,0x400),(BUFFERS,0x800),(TAIL,0x10),(EXTRA,0x80),(LIMIT,4),(STACK+c.phase-2048,2560)):
        for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
    d=descriptor(c);mem[d]=c.flags
    put(mem,d+8,0x10203+c.seed);put(mem,d+12,0x7F0011+c.seed)
    put(mem,LIMIT,u32(c.limit))
    assert not STACK+c.phase-2048 <= NODE < STACK+c.phase+512
    assert NODE+0x110 in public(mem,c), 'Resource outputs must be observed'
    return mem
def public(mem,c):return{a:v for a,v in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def snapshot(mem,c,home):
    return tuple(read(mem,NODE+x)for x in (0x18,0x1C,0x68,0xFC,0x104,0x108,0x10C,0x110,0x114,0x118))+(mem[NODE+0x100],read(mem,LIMIT),read(mem,home+16))

def effect(mem,c,target,a,number,home):
    value=0xABCD1234
    if target==ALLOC:
        if c.mutation:mem[descriptor(c)+4]^=0x55
        value=NODE if c.success else 0
    elif target==COPY:
        # This bounded provider contract copies disjoint ranges, or identical ranges.
        assert 0<=a[2]<=0x100
        data=[mem[a[1]+i]for i in range(a[2])]
        for i,b in enumerate(data):mem[a[0]+i]=b
        value=a[0]
    elif target==SETUP:
        for at,v in zip(a[2:],(BUFFERS,3,EXTRA,EXTRA+16,CHILD if c.alias!=3 else NODE-0x360)):
            put(mem,at,v,1 if at==NODE+0x70 else 4)
        value=1 if c.failure else 0 # Parent deliberately ignores setup status.
    elif target==IDENT:
        for i in range(16):put(mem,a[0]+i*4,0x3F800000 if i%5==0 else 0)
        if c.mutation==3:put(mem,NODE+0x68,ALT)
        if c.private==2:put(mem,home+8,0xC0600000)
    elif target==APPLY:
        if c.mutation:
            put(mem,NODE+0xFC,0xCAFEBABE);mem[NODE+0x100]=0x77;put(mem,NODE+0x118,0xFEDCBA98)
        if c.private==1:put(mem,home+16,0x55667788)
    elif target==BUFFER:
        value=0 if c.failure and number==2 else BUFFERS+0x100*number
        if c.mutation==1 and number==1:put(mem,LIMIT,2)
        if c.mutation==2 and number==2:put(mem,LIMIT,0xFFFFFFFF)
    elif target==FINAL:value=0 if c.failure else TAIL
    else:raise AssertionError(hex(target))
    return u32(value)

def reference(initial,c,home=None,arguments=None):
    mem=dict(initial);home=STACK+c.phase if home is None else home
    d,selector,scale,records,value,extra,mode,owner=args(c)if arguments is None else arguments
    put(mem,home+8,scale);calls=[];observations=[];numbers=Counter()
    def call(t,*a):
        a=tuple(map(u32,a));calls.append((t,a));observations.append(snapshot(mem,c,home));numbers[t]+=1
        return effect(mem,c,t,a,numbers[t],home)
    flags=mem[d];kind=91 if flags&128 else 76 if flags&16 else 54
    node=call(ALLOC,kind,owner,u32(extra+0x120),1,mode&255,1)
    if not node:return public(mem,c),calls,observations,0
    call(COPY,node+16,d,88)
    call(SETUP,read(mem,node+24),read(mem,node+28),node+108,node+112,node+116,node+120,node+104)
    call(IDENT,node+124);call(IDENT,node+188)
    put(mem,read(mem,node+104)+992,node+124)
    put(mem,read(mem,node+104)+996,node+188)
    call(APPLY,read(mem,node+104),1,selector,read(mem,home+8),0,0)
    put(mem,node+252,records);value=read(mem,home+16);mem[node+256]=0;put(mem,node+280,value)
    for i in range(4):put(mem,node+260+4*i,0)
    put(mem,node+276,0)
    if records:
        index=0
        while index<=signed(read(mem,LIMIT)):
            assert index<8,'unbounded provider contract'
            put(mem,node+260+4*index,call(BUFFER,records));index+=1
        put(mem,node+276,call(FINAL))
    return public(mem,c),calls,observations,node

class Machine(q.FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.c=c;self.home=STACK+c.phase
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=args(c)if arguments is None else arguments,s={},connected=connected)
        self.initial=dict(self.memory);self.fcsr=0;self.fp_operations=[];self.observations=[];self.numbers=Counter();self.before_f=self.f[:]
    def record_call(self,t):
        assert t in COUNTS,hex(t)
        a=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(snapshot(self.memory,self.c,self.home));self.numbers[t]+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.numbers[t],self.home)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value

def observable(x):return public(x.memory,x.c),x.calls,x.observations,x.r[2]
def check(words,c):
    x=Machine(words,c).run();want=reference(x.initial,c)
    assert observable(x)==want,dict(case=str(c),parts=[a==b for a,b in zip(observable(x),want)],calls=x.calls,want_calls=want[1])
    assert all(x.r[i]==x.before[i]for i in (*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:]
    return x
def streams():
    rows=[list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()))]
    for path in ('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):rows.append(m.bound_blob(*m.payload(O/path,m.FN),m.symbol_table))
    assert rows[0]==rows[2]==rows[3]and sum(a!=b for a,b in zip(rows[0],rows[1]))==4
    return rows
def cases():
    rows=[]
    for i,(flags,success,records,limit)in enumerate(itertools.product(range(256),(0,1),(0,2),(-1,3))):
        rows.append(Case(flags=flags,success=success,records=records,limit=limit,mode=(0,0x123400FE,0xFFFFFFFF)[i%3],phase=8*(i%2),seed=i%2))
    for i,(f,lim,mut)in enumerate(itertools.product((0,16,128,144),(-2,0,1,4,5),range(4))):
        rows.append(Case(flags=f,limit=lim,mutation=mut,private=i//3%3,alias=i//4%4,failure=i//2%2,scale=0x3F800000,phase=8*(i%2)))
    rows.extend(Case(flags=128,alias=alias,mutation=mut,private=priv)for alias,mut,priv in itertools.product(range(4),range(4),range(3)))
    rows.extend(Case(extra=extra,scale=scale)for extra,scale in itertools.product((0x7FFFFFFF,0xFFFFFF00),(0,0x80000000,0x7F800000,0x7FC12345,0x7FA00001)))
    return rows
def main():
    target_packet.prepare()
    programs=streams();rows=cases();seen=set()
    for c in rows:
        xs=[check(w,c)for w in programs]
        assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);seen.update(xs[0].visits)
    prefixes=0
    for c in (Case(success=0),Case(),Case(records=0),Case(mutation=1,private=1),Case(mutation=3,alias=3),Case(limit=5,failure=1,phase=8)):
        full=Machine(programs[0],c).run()
        for cut in range(full.all_accesses):
            xs=[]
            for w in programs:
                x=Machine(w,c);x.cut=cut
                try:x.run();raise AssertionError('missing cut')
                except q.AccessBoundary:xs.append(x)
            assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);prefixes+=1
    controls=[]
    for label,old,new,c in [('wrong-default-kind',0x24100036,0x24100035,Case()),('wrong-priority-mask',0x304E0080,0x304E0040,Case(flags=128)),('wrong-copy-size',0x24060058,0x24060057,Case()),('wrong-second-matrix-home',0xAD9103E4,0xAD9103DC,Case()),('wrong-clear-count',0x2A210004,0x2A210003,Case(records=0)),('wrong-value-store',0xAE6D0118,0xAE6D011C,Case())]:
        bad=programs[0][:];assert bad.count(old)==1;bad[bad.index(old)]=new
        try:check(bad,c);raise RuntimeError('ineffective '+label)
        except AssertionError as e:assert not any(s in str(e).lower()for s in ('opcode','unmapped','unknown'))
        controls.append(label)
    missing=set(range(ENTRY,ENTRY+436,4))-seen
    report=dict(cases_per_stream=len(rows),executions=len(rows)*4,streams=4,executed_words=109-len(missing),unexecuted_words=[hex(x)for x in sorted(missing)],fault_prefix_quads=prefixes,full_modeled_register_FPR_memory_and_trace_states_equal=True,all256_descriptor_flags=True,provider_mutations_and_dynamic_bound_reload=True,setup_failure_status_ignored=True,guest_aliases_and_incoming_homes=True,opaque_providers_not_full_implementations=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report

if __name__=='__main__':main()
