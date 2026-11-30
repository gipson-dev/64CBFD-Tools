from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Independent oscillator semantics, ABI/caller checks and nonlocal unwind execution."""
from dataclasses import dataclass
from pathlib import Path
import itertools,json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments import game_vm_oscillator_150ae2a0_compile as build
from tools.experiments.game_vm_oscillator_150ae2a0_owner import bound
ENTRY=0x150ae2a0;WRAP=0x15144b68;SINE=0x15047d60;TIME=0x800be9a4;COEFS=(0x8009f750,0x8009f754,0x8009f758,0x8009f75c);FIELDS=(0x20,0x28,0x178,0x17c)
U=lambda x:x&0xffffffff
class MemoryBoundary(Exception):pass
def get(m,p,n=4):
    p=U(p)
    if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
    return read(m,p,n)
def store(m,p,v,n=4):
    p=U(p)
    if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
    put(m,p,v,n)
def data(m,p,n):return bytes(m[U(p+i)]for i in range(n))
def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
def fbits(x):
    try:return bits(x)
    except OverflowError:return bits(math.copysign(math.inf,x))
def add(a,b):return fbits(floating(a)+floating(b))
def mul(a,b):return fbits(floating(a)*floating(b))
@dataclass(frozen=True)
class Case:
    time:int=0x3f800000
    phases:tuple=(0x3e800000,0xbfc00000)
    coefs:tuple=(0x3d851eb8,0x3d463f14,0x40458107,0x40bd3f7e)
    results:tuple=(0x3f000000,0x3f800000,0x3f400000,0xbf000000)
    mutation:int=0
    alias:int=-1
    alias_global:int=0
    phase:int=0
    seed:int=0
    @property
    def record(self):return 0x30000 if self.alias<0 else(TIME,*COEFS)[self.alias_global]-self.alias

def fixture(c):
    m={STACK+i:(i*17+165+c.seed*29)&255 for i in range(-2048,2048)}
    for p,n in((c.record-32,448),(TIME-16,48),(COEFS[0]-16,48)):
        for i in range(n):m.setdefault(U(p+i),(i*29+90+c.seed*7)&255)
    put(m,c.record+0x20,0x40a00000);put(m,c.record+0x28,0xc0c00000);put(m,c.record+0x178,c.phases[0]);put(m,c.record+0x17c,c.phases[1]);put(m,TIME,c.time)
    for p,v in zip(COEFS,c.coefs):put(m,p,v)
    return m

def mutate(m,c,stage):
    if not c.mutation&(1<<(stage-1)):return
    for off,v in((0x178,fbits(stage+0.25)),(0x17c,fbits(-stage-0.5)),(0x20,fbits(10.0+stage))):store(m,c.record+off,v)
    store(m,TIME,fbits(stage*0.5))
    for p,v in zip(COEFS,(stage*0.125,-stage*0.25,stage+2.0,-stage-3.0)):store(m,p,fbits(v))

class Semantics:
    def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[]
    def run(self):
        c=self.c;m=self.m;p=c.record
        store(m,p+0x178,add(get(m,p+0x178),mul(get(m,COEFS[0]),get(m,TIME))))
        store(m,p+0x17c,add(get(m,p+0x17c),mul(get(m,COEFS[1]),get(m,TIME))))
        for i,(target,src,dst)in enumerate(((WRAP,0x178,0x178),(WRAP,0x17c,0x17c),(SINE,0x178,0x20),(SINE,0x17c,0x28))):
            self.calls.append((target,(get(m,p+src),)));mutate(m,c,i+1);value=c.results[i]
            if i>=2:value=mul(value,get(m,COEFS[i]))
            store(m,p+dst,value)

class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None):
        self.c=c;super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(c.record,));self.before=self.r[:];self.before_f=self.f[:]
    def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
    def put(self,p,v,n):
        if self.recording and(p%n or any(U(p+i)not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
        super().put(p,v,n)
    def record_call(self,target):
        assert target in(WRAP,SINE),hex(target);a=(self.f[12],);self.calls.append((target,a));self.events.append(('CALL',target,a))
    def hook(self,target):
        stage=len(self.calls);assert stage<=4;mutate(self.memory,self.c,stage)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=0xa5000002;self.hi,self.lo=0xa5000010,0xa5000011;self.f[0]=self.c.results[stage-1]

def streams():
    words=[list(struct.unpack('>47I',(O/'original-function.bin').read_bytes()))]
    for path in('qualified-owner.o','replay-proposed-generated.o','replay-proposed-generic.o'):words.append(list(struct.unpack('>47I',bound(O/path,'func_150AE2A0'))))
    assert all(w==words[0]for w in words);return words
def cases():
    result=[Case(time=t,mutation=mut,phase=phase,seed=mut)for t,mut,phase in itertools.product((0,0x80000000,0x3f000000,0x3f800000,0xbf800000,0x41200000,0x7f800000,0xff800000,0x7fc12345),range(16),(0,8))]
    for v,axis in itertools.product((0,0x80000000,1,0x007fffff,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc54321),range(2)):
        p=list(Case().phases);p[axis]=v;result.append(Case(phases=tuple(p),seed=axis))
    result +=[Case(alias=off,alias_global=g,mutation=mut,seed=off,phase=phase)for g,off,mut,phase in itertools.product(range(5),FIELDS+(0x174,),(0,15),(0,8))]
    result +=[Case(seed=seed)for seed in range(256)]
    return result
def saved(m):return all(m.r[r]==m.before[r]for r in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.before_f[20:]
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def finish(m):
    try:m.run();return None
    except(AccessBoundary,MemoryBoundary)as error:return(type(error).__name__,error.args)

def controls(words):
    substitutions=[('return',40,0x24020000),('cached-time',15,0x46003106),('second-rate',18,words[18]^2),('first-wrap-argument',17,0xc60c017c),('missing-first-wrap-store',23,0),('wrong-Z-destination',42,0xe60a0020),('wrong-S0-restore',44,0x8fb0001c),('wrong-pointer-home',27,0x8fa20024)];rows=[]
    for label,index,new in substitutions:
        bad=words[:];assert bad[index]!=new;bad[index]=new;failed=False
        for c in [Case(),Case(alias=0x178),Case(mutation=15)]:
            model=Semantics(c);model.run();machine=Machine(bad,c)
            try:failure=finish(machine)
            except AssertionError as error:
                assert 'opcode'not in str(error).lower();failure=('assertion',str(error))
            failed=bool(failure)or machine.r[2]!=1 or not saved(machine)or machine.calls!=model.calls or public(machine.memory)!=public(model.m)
            if failed:break
        assert failed,('ineffective control',label);rows.append(dict(name=label,index=index,rejected=True))
    return rows

def caller(words):
    window=list(struct.unpack('>13I',(O/'original-caller.bin').read_bytes()));count=0
    class Caller(Machine):
        def __init__(self,w,c,index,flag):
            super().__init__(w,c);self.code.update(zip(range(0x15132244,0x15132278,4),window));self.entry=0x15132244;self.current_pc=self.entry;self.r[16]=c.record;self.r[5]=flag
            self.memory[c.record+0x71]=index
            for i in range(100):self.memory[0x800898b0+i]=0
            put(self.memory,0x800898dc,ENTRY);self.code[0x15132278]=0;self.code=WindowCode(self.code,self);self.code.ends=(0x15132278,)
        def record_call(self,t):
            if t==ENTRY:
                assert self.r[4]==self.c.record;self.events.append(('TARGET',t));return
            super().record_call(t)
    for index,flag,mutation,phase in itertools.product((0,11),(0,1,255),(0,15),(0,8)):
        c=Case(mutation=mutation,phase=phase);machines=[]
        for w in words:
            machine=Caller(w,c,index,flag);initial=dict(machine.memory);model=Semantics(c,initial)
            if index:model.run()
            try:machine.run();raise AssertionError('Missing caller-window stop')
            except WindowBoundary:pass
            assert public(machine.memory)==public(model.m)and machine.calls==model.calls and machine.r[5]==flag
            assert machine.r[2]==(1 if index else 0);machines.append(machine)
        assert all(state(m)==state(machines[0])for m in machines);count+=1
    return count

def main():
    target_packet.prepare()
    words=streams();count=0;visited=set()
    for c in cases():
        model=Semantics(c);model.run();machines=[]
        for w in words:
            machine=Machine(w,c);assert finish(machine)is None
            assert machine.r[2]==1 and saved(machine)and machine.calls==model.calls and public(machine.memory)==public(model.m),c
            visited.update(machine.visits);machines.append(machine)
        assert all(state(m)==state(machines[0])for m in machines);count+=1
    assert len({p for p in visited if ENTRY<=p<ENTRY+188})==47
    prefixes=0
    for c in(Case(),Case(mutation=15),Case(alias=0x178)):
        done=Machine(words[0],c);assert finish(done)is None
        for cut in range(done.all_accesses+1):
            machines=[];failures=[]
            for w in(words[0],words[1],words[2]):
                machine=Machine(w,c);machine.cut=cut;failures.append(finish(machine));machines.append(machine)
            assert all(f==failures[0]for f in failures)and all(state(m)==state(machines[0])for m in machines);prefixes+=1
    negative=controls(words[0]);called=caller(words)
    q=dict(cases=count,executions=count*4,all47_words_executed=True,all_original_raw_padded_full_machine_state_and_trace_equal=True,independent_public_model=True,fresh_timestep_and_post_helper_field_and_coefficient_reloads=True,global_alias_cases=True,access_cut_triplets=prefixes,effective_instruction_controls=len(negative),caller_cases=called,caller_executions=called*4,actual13word_callback_window_executed=True,index_zero_bypasses_callback=True,result1_keeps_actor=True,complete_parent_claimed=False,hardware_FCSR_or_NaN_payload_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest-controls.json').write_text(json.dumps(negative,indent=2)+'\n');(O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
