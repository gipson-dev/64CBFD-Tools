"""Constructor reference, defined packet fields, complete guest output and access cuts."""
from tools.experiments.game_owner_ray_150efec8_match import *
from dataclasses import dataclass,asdict,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
ENTRY=0x150efec8;SELECT=0x151d8fe0;ALTERNATE=0x151fffa0;FACTORY=0x151407d0;COPY=0x10022ec0;ALLOCATOR=0x1513d524
OWNER=0x81100040;OUTPUT=0x81102000;CALLBACK=0x8008fd00;C0=0x800a1830;C1=0x800a1834;COUNT=0x800dc9f0
SOURCE_TOKEN=0xfeed0098;DESC_TOKEN=0xfeed0040;LINK_TOKEN=0xfeed0034
U=lambda x:x&0xffffffff
FLOATS=(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f7fffff,0x7f800000,0xff800000,0x7fc12345,0x7f812345)
@dataclass(frozen=True)
class Case:
    seed:int=0;outcome:int=1;mutation:int=0;phase:int=0;alias:int=0;alternate:int=0;stack_owner:int=0
def owner(c):return STACK+c.phase+0x100 if c.stack_owner else OWNER
def output(c):return owner(c)-0x100 if c.alias and not c.stack_owner else OUTPUT
def args(c):return (owner(c),U(0xabcd1200+c.seed*37),U(0x12348000+c.seed*53),U(0x98760000+c.seed*71),U(0xface0000+c.seed*97),U(0x81234567+c.seed*0x10001),U(0xbad00000+c.seed*113),U(0x89abcdef+c.seed))
def addresses(c):
    return tuple(sorted({p+i for p,n in((owner(c)-16,0x240),(output(c)-16,0x220),(CALLBACK-4,12),(C0-4,16),(COUNT-4,12)) for i in range(n)}))
def public(m,c,phase=0,native=False):
    ignored=set();out=output(c)
    if c.outcome and phase==1:ignored.update(range(out+0x170,out+0x17c))
    if native and c.outcome and phase:
        ignored.update((out+0x1e,out+0x1f));ignored.update(range(out+0x64,out+0x70))
        ignored.update(range(out+0x16a,out+0x170))
        if phase==2:ignored.update((out+0x176,out+0x177))
    return bytes(0 if p in ignored else m[p] for p in addresses(c))
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1536)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in addresses(c)})
    put(m,CALLBACK,ALTERNATE if c.alternate else SELECT);put(m,C0,0x3f333333);put(m,C1,0x358637bd)
    put(m,COUNT,(0,0xffffffff,0x7fffffff,0x80000000)[c.seed%4]);m[owner(c)+0x3b]=(c.seed*31+0x87)&255
    return m
def callback_effect(m,c):
    if c.mutation&1:m[owner(c)+0x3b]^=0x55;put(m,owner(c)+0x50,0x13579bdf+c.seed)
    if c.mutation&2:put(m,C0,FLOATS[c.seed%len(FLOATS)]);put(m,C1,FLOATS[(c.seed+3)%len(FLOATS)]);put(m,CALLBACK,ALTERNATE if not c.alternate else SELECT)
    if c.mutation&4:
        for i in range(1,8):put(m,STACK+c.phase+4*i,0xdead0000+c.seed*37+i)
def callback_result(c):return (c.seed*73+0xc1)&255
def allocation_effect(m,c):
    if c.mutation&8:m[owner(c)+0x3b]^=0xaa;put(m,owner(c)+0x50,0x2468ace0+c.seed)
    if c.outcome:
        for i in range(0x110):m[output(c)+i]=(c.seed*7+i*19+0x35)&255
def factory_effect(m,c,source,descriptor):
    m[descriptor+1]=3;put(m,descriptor+0x40,read(m,descriptor+0x40)|0x40400000);allocation_effect(m,c)
    if not c.outcome:return 0
    descriptor_blob=bytes(m[descriptor+i] for i in range(88))
    for i,b in enumerate(descriptor_blob):m[output(c)+0x18+i]=b
    blob=bytes(m[source+i] for i in range(0x6c))
    for i,b in enumerate(blob):m[output(c)+0x110+i]=b
    put(m,output(c)+0x154,0);m[output(c)+0x169]=255;put(m,COUNT,U(read(m,COUNT)+1));return output(c)
def reference(initial,c):
    m=dict(initial);home=STACK+c.phase;sp=home-248;source=sp+0x98;descriptor=sp+0x40;link=sp+0x34;a=args(c);calls=[];obs=[]
    for i in(1,2,3):put(m,home+4*i,a[i])
    put(m,link,a[0]);m[link+4]=m[a[0]+0x3b];m[link+5]=a[1]&255;put(m,link+8,a[5])
    target=read(m,CALLBACK);calls.append((target,()));obs.append((public(m,c),b'',b'',b''));callback_effect(m,c)
    m[descriptor]=callback_result(c);m[descriptor+1]=3;put(m,descriptor+2,0x2203,2);put(m,descriptor+4,300,2)
    put(m,descriptor+8,0);put(m,descriptor+12,0)
    for i,v in enumerate((read(m,home+8)&255,read(m,home+12)&255,read(m,home+16)&255,255)):m[descriptor+16+i]=v
    for off,v in((0x14,0x42c80000),(0x18,0x42c80000),*((o,0) for o in range(0x1c,0x34,4)),*((o,0x3f800000) for o in range(0x34,0x40,4)),(0x40,0xcd2002),(0x48,0)):put(m,descriptor+off,v)
    for i,v in enumerate((255,255,0,6)):m[descriptor+0x44+i]=v
    for off,v in((0,0x43200000),(4,0x43200000),(8,0x42a00000),(12,0x42a00000),(16,0x3f000000),(20,0x3f000000),(24,0x3f800000),(28,read(m,C0)),(32,read(m,C1)),*((o,0xffffffff) for o in range(0x24,0x44,4)),(0x44,0),(0x48,0x3f800000)):put(m,source+off,v)
    for off in range(0x4c,0x54,2):put(m,source+off,0,2)
    for i,v in enumerate((255,255,255,255,10,255)):m[source+0x54+i]=v
    channel=read(m,home+24)&255;context=read(m,home+28)
    call=(SOURCE_TOKEN,108,DESC_TOKEN,30,0,0,0,0xffffffff,channel,context);calls.append((FACTORY,call))
    obs.append((public(m,c),bytes(m[source+i] for i in range(90)),bytes(m[descriptor+i] for i in range(76)),b''))
    value=factory_effect(m,c,source,descriptor)
    if value:
        calls.append((COPY,(value+0x170,LINK_TOKEN,12)));obs.append((public(m,c,phase=1),b'',b'',bytes(m[link+i] for i in range(12))))
        for i in range(12):m[value+0x170+i]=m[link+i]
    return m,calls,obs,value
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.raw=raw;self.root_home=STACK+c.phase;self.source=self.root_home-248+(0x8c if raw else 0x98);self.descriptor=self.root_home-248+(0x34 if raw else 0x40);self.link=self.root_home-248+(0xec if raw else 0x34)
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,connected=connected,arguments=args(c) if arguments is None else arguments)
        if raw:
            padding_initial=dict(self.memory)
            # Couple only indeterminate source padding; every initialized field is produced by code.
            for i in (6,7,*range(0x4c,0x58)):self.memory[self.descriptor+i]=padding_initial[self.root_home-248+0x40+i]
            for i in (6,7):self.memory[self.link+i]=padding_initial[self.root_home-248+0x34+i]
            for i in range(0x5a,0x60):self.memory[self.source+i]=padding_initial[self.root_home-248+0x98+i]
        self.initial=dict(self.memory);self.calls=[];self.observations=[];self.code=TrackedCode(self.code,self)
        for r in(*range(1,29),30):self.r[r]=U(0x91827364+c.seed*0x10203+r*0x1020304)
        self.r[4:8]=args(c)[:4];self.r[0]=0;self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        if t in(SELECT,ALTERNATE):a=();ob=(public(self.memory,self.c),b'',b'',b'')
        elif t==FACTORY:
            a=list(self.arguments(10));assert a[0]==self.source and a[2]==self.descriptor;a[0]=SOURCE_TOKEN;a[2]=DESC_TOKEN
            ob=(public(self.memory,self.c),bytes(self.memory[self.source+i] for i in range(90)),bytes(self.memory[self.descriptor+i] for i in range(76)),b'')
        else:
            assert t==COPY,hex(t);a=list(self.arguments(3));assert a[1]==self.link and a[2]==12;a[1]=LINK_TOKEN
            ob=(public(self.memory,self.c,phase=1),b'',b'',bytes(self.memory[self.link+i] for i in range(12)))
        a=tuple(map(U,a));self.calls.append((t,a));self.observations.append(ob);self.events.append(('CALL',t,a))
    def clobber(self,value):
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(0xa5000000+r+self.c.seed*0x10000+len(self.calls))
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=U(value);self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def hook(self,t):
        if t in(SELECT,ALTERNATE):callback_effect(self.memory,self.c);value=callback_result(self.c)
        elif t==FACTORY:value=factory_effect(self.memory,self.c,self.source,self.descriptor)
        else:
            assert t==COPY;a=self.arguments(3);blob=bytes(self.memory[a[1]+i] for i in range(a[2]))
            for i,b in enumerate(blob):self.memory[a[0]+i]=b
            value=a[0]
        self.clobber(value)
    def verify(self,expected):
        m,calls,obs,value=expected
        assert public(self.memory,self.c)==public(m,self.c),('Public RAM',self.c,next((p for p in addresses(self.c) if self.memory[p]!=m[p]),None))
        assert self.calls==calls,('Provider arguments',self.c,self.calls,calls)
        assert self.observations==obs,('Defined provider observations',self.c,next((j for j,(a,b) in enumerate(zip(self.observations,obs)) if a!=b),None))
        assert self.r[2]==value and self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31]
        assert self.f[20:]==self.before_f[20:]
def corpus():
    for seed in range(96):
        for outcome in(0,1):yield Case(seed,outcome,seed%16,(seed&1)*8,seed%3==0,seed%2,seed%7==0)
    for seed in range(16):yield Case(seed,1,15,0,1,1,0)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v3.o','candidate-v17-owner.o','normalized-v18.o')]
def state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v20.json';assert not dest.exists();programs=streams();coverage=[set(),set(),set()];cases=calls=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c);models=[]
        for j,w in enumerate(programs):
            m=first if j==0 else Machine(w,c,raw=j==1);m.run();m.verify(expected);coverage[j]|=m.visits;models.append(m)
        assert state(models[0])==state(models[2]);cases+=1;calls+=len(expected[1])
    assert all(len(seen)==137 for seen in coverage),[len(v) for v in coverage]
    cuts=0
    for c in(Case(3,1,15,8,1,1),Case(7,0,3),Case(9,1,2,0,0,0,1)):
        limit=Machine(programs[0],c).run().all_accesses
        for cut in range(limit+1):
            models=[];outcomes=[]
            for w in(programs[0],programs[2]):
                m=Machine(w,c);m.cut=cut
                try:m.run();outcomes.append('return')
                except AccessBoundary:outcomes.append('cut')
                models.append(m)
            assert outcomes[0]==outcomes[1] and state(models[0])==state(models[1]);cuts+=1
    report=dict(passed=True,cases=cases,executions=cases*3,all_137_words_visited=True,provider_calls=calls,original_normalized_complete_state_and_access_cut_pairs=cuts,
        full_final_public_RAM_including_coupled_padding_equal=True,initialized_source_prefix_90_descriptor_74_and_owner_snapshot_qualified=True,
        mutable_callback_binding_constants_owner_and_incoming_homes=True,heap_owner_aliases_and_null_allocation_and_full_pointer_return=True,
        unknown_copied_tail_masked_only_before_its_owner_link_overwrite=True,source_descriptor_and_link_padding_initial_states_explicitly_coupled=True,full_88_byte_descriptor_and_108_byte_source_copy_checked=True,
        raw_precise_fault_equivalence_and_portable_indeterminate_byte_values_claimed=False,providers_explicit_contracts_not_transitive_gameplay=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
