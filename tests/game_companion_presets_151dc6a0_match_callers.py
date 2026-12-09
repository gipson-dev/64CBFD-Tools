"""Execute the complete actual 48-word caller with each complete target stream."""
from tools.tests.game_companion_presets_151dc6a0_match_guest import *
CALLER=0x151dc8bc;FACTORY=0x15149130;COPY=0x10022ec0;RECORD=0x81500040
@dataclass(frozen=True)
class Parent:
    child:Case;companions:int=1;lifetime:int=300;flag:int=0xab;allocated:int=1;factory_mutation:int=0
def initial(c):
    m=fixture(c.child)
    for i in range(-16,96):m[RECORD+i]=(i*13+c.child.seed*7+90)&255
    return m
def visible(m,c):return public(m,c.child)+data(m,RECORD-16,112)
def expected(initial_memory,c):
    child=c.child;home=STACK+child.phase;m=dict(initial_memory);calls=[];root_obs=[];packets=[]
    args=(point(child),c.lifetime,c.companions,c.flag,child.group,child.context)
    for i,a in enumerate(args):put(m,home+i*4,U(a))
    put(m,home-28,0xdead0000)
    if c.companions&255:
        actual=replace(child,group=child.group&255)
        calls.append((ENTRY,(point(child),actual.group,U(child.context))))
        m,childcalls,root_obs=reference(m,actual,home=home-72);calls+=childcalls
        for i in range(4):put(m,home-72+i*4,0xb5000000+i)
    pointer=read(m,home);payload=home-20
    for i in range(12):m[payload+i]=m[pointer+i]
    put(m,payload+12,0);put(m,payload+16,m[home+15],1)
    calls.append((FACTORY,(U(H(read(m,home+4))),0xffffffff,91,0xffffffff,1,0,20,m[home+19],read(m,home+20))))
    if c.factory_mutation:put(m,point(child)+8,F(-17.))
    for i in range(4):put(m,home-72+i*4,0xb5000000+i)
    if c.allocated:
        a=(RECORD+40,payload,20);calls.append((COPY,a));packets.append(data(m,payload,20))
        for i in range(20):m[RECORD+40+i]=m[payload+i]
    return m,calls,root_obs,packets
class ParentMachine(Machine):
    def __init__(self,caller,root,c):
        self.parent=c;self.c=replace(c.child,group=c.child.group&255);self.home=STACK+self.c.phase-72
        self.integer_index=0;self.child_ordinal=0
        connected=dict(zip(range(ENTRY,ENTRY+540,4),root))
        arguments=(point(c.child),U(c.lifetime),U(c.companions),U(c.flag),U(c.child.group),U(c.child.context))
        FactoryOracle.__init__(self,caller,initial(c),self.c,entry=CALLER,s=SYMBOLS,connected=connected,arguments=arguments)
        self.initial=dict(self.memory);self.observations=[];self.call_states=[];self.copy_packets=[];self.entries=[]
        self.code=TrackedCode(self.code,self)
        for reg in (*range(1,29),30):self.r[reg]=U(0x91827364+self.c.seed*0x10203+reg*0x1020304)
        self.r[4:8]=list(arguments[:4]);self.r[0]=0
        self.f[:]=[U(0xabc12345+i*0x1234567+self.c.seed) for i in range(32)]
        self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:]
    def record_call(self,target):
        if target in ARITY:
            args=tuple(map(U,self.arguments(ARITY[target])));self.child_ordinal+=1
            self.observations.append((target,public(self.memory,self.c),data(self.memory,args[0],72) if target==BAND else None))
            if target==BAND:assert args[0]==self.home-72 and args[1]==args[0]+8
        else:
            assert target in (ENTRY,FACTORY,COPY),hex(target)
            args=tuple(map(U,self.arguments(3 if target in (ENTRY,COPY) else 9)))
            if target==ENTRY:
                assert self.r[29]==self.home;self.entries.append(args)
            if target==COPY:self.copy_packets.append(data(self.memory,args[1],args[2]))
        self.calls.append((target,args));self.events.append(('CALL',target,args))
        self.call_states.append((dict(self.memory),self.r[:],self.f[:],self.hi,self.lo))
    def hook(self,target):
        if target in ARITY:
            value=service(self.memory,self.c,target,self.calls[-1][1],self.home,self.child_ordinal,self.integer_index)
            if target==INTEGER:self.integer_index+=1
        elif target==FACTORY:
            if self.parent.factory_mutation:put(self.memory,point(self.c)+8,F(-17.))
            value=RECORD if self.parent.allocated else 0
        elif target==COPY:
            d,s,n=self.calls[-1][1]
            for i in range(n):self.memory[d+i]=self.memory[s+i]
            value=d
        else:raise AssertionError(('Unexpected bounded provider',hex(target)))
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=U(0xa5000000+reg+self.c.seed*0x10000)
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value
        if target==FLOAT:self.f[0]=value
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify_parent(self,truth):
        m,calls,obs,packets=truth
        assert visible(self.memory,self.parent)==visible(m,self.parent),('Parent public bytes',self.parent)
        assert self.calls==calls,('Parent calls',self.parent,self.calls,calls)
        assert self.observations==obs and self.copy_packets==packets,('Root observations/copied payload',self.parent)
        assert len(self.entries)==bool(self.parent.companions&255)
        assert self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31] and self.f[20:]==self.before_f[20:]
def cases():
    for seed in range(32):
        for companions in (0,1,255):
            for allocated in (0,1):
                child=Case(seed,(0,0x7f,0xffffff80,0xffffffff)[seed%4],(0,0xffffffff,0x80000000)[seed%3],(seed//4)%16,(seed&1)*8)
                yield Parent(child,companions,(-32768,-1,0,32767)[seed%4],0xabcdef00|(seed*37&255),allocated,seed&1)
def main():
    dest=O/'callers-v18.json';assert not dest.exists()
    caller=struct.unpack('>48I',(O/'func_151DC8BC-original-v13.bin').read_bytes());programs=streams()
    seen=[set(),set(),set()];count=0;entries=0
    for c in cases():
        first=ParentMachine(caller,programs[0],c);truth=expected(first.initial,c);models=[]
        for j,root in enumerate(programs):
            m=first if j==0 else ParentMachine(caller,root,c);m.run();m.verify_parent(truth);models.append(m);seen[j]|=m.visits
        assert final_state(models[0])==final_state(models[1])==final_state(models[2]),('Complete caller states',c)
        count+=1;entries+=len(models[0].entries)
    wanted=set(range(CALLER,CALLER+192,4))|set(range(ENTRY,ENTRY+540,4));assert all(s==wanted for s in seen)
    replacements={}
    for name,old,new in (('group-home-byte',0x93a5005b,0x93a5005a),('context-word',0x8fa6005c,0x8fa60058),('copy-size',0x24060014,0x24060010)):
        hits=[i for i,w in enumerate(caller) if w==old];assert len(hits)==1,(name,hits);replacements[name]=(hits[0],new)
    controls={}
    for name,(i,w) in replacements.items():
        bad=list(caller);bad[i]=w
        for c in cases():
            m=ParentMachine(tuple(bad),programs[0],c);truth=expected(m.initial,c);m.run()
            try:m.verify_parent(truth)
            except AssertionError:controls[name]=dict(index=i,case=c.child.__dict__,companions=c.companions,allocated=c.allocated);break
        else:raise AssertionError(('Ineffective caller control',name))
    result=dict(passed=True,cases=count,executions=count*3,original_caller_words=48,root_words=135,
        root_entries_per_stream=entries,all_original_caller_and_target_words_visited=True,
        root_actual_typed_interface='void (vertex *, u8, s32)',
        companions_zero_nonzero_and_allocation_success_failure_qualified=True,
        full_literal_twenty_byte_parent_payload_including_padding_qualified=True,
        source_and_output_mutations_and_late_parent_capture_qualified=True,
        complete_memory_GP_FP_HI_LO_traces_and_call_states_equal=True,
        effective_original_caller_controls=controls,all_controls_complete_normally=True,
        factory_copy_and_nine_child_services_explicitly_bounded=True,
        upstream_dispatcher_and_actual_provider_execution_not_claimed=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
