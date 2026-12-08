"""Execute the complete 412-word retail frame driver with the expiration connected."""
from tools.tests.game_shared_resource_expiration_15084a18_match_guest import *
from dataclasses import replace
from tools.tests import game_frame_driver_oracle as driver
import textwrap
PARENT=0x1501878C
PWORDS=struct.unpack('>412I',(O/'func_1501878C-original-v23.bin').read_bytes())
class Code(driver.DriverCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return']:self.owner.child_return()
        if pc==self.owner.halt and not getattr(self.owner,"halt_iteration_seen",False):
            self.owner.halt_iteration_seen=True
            return TrackedCode.__getitem__(self,pc)
        return super().__getitem__(pc)
class Parent(driver.DriverOracle):
    def __init__(self,words,c,parameters,parent=PWORDS):
        message,count,pattern,disabled,stop,mode=parameters[:6]
        initial=driver.fixture(message,count,pattern,disabled,stop);initial.update(fixture(c))
        if len(parameters)>6:initial[driver.NEXT]=parameters[6]
        self.c=c;self.parameters=parameters;self.initial=dict(initial);self.addresses=public_addresses(c);self.active=None;self.root_entries=0;self.boundaries=[];self.parent_calls=[];self.parent_obs=[]
        super().__init__(parent,initial,pattern,mode,c.phase,connected={ENTRY+4*i:w for i,w in enumerate(words)})
        self.code=Code(self.code,self);self.caller_trace=[]
    run=Machine.run
    def get(self,p,n):
        value=super().get(p,n)
        if self.own_instruction and self.active is None:self.caller_trace.append(('R',p,n,value))
        return value
    def put(self,p,v,n):
        super().put(p,v,n)
        if self.recording and self.own_instruction and self.active is None and hasattr(self,'caller_trace'):self.caller_trace.append(('W',p,n,v&((1<<(n*8))-1)))
    def record_call(self,t):
        if self.active is not None:
            assert t in(PAIR,SERVICE,FREE),hex(t);args=tuple(map(U,self.arguments(2 if t==PAIR else 1)))
            self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(public_bytes(self.memory,self.c,self.addresses));return
        super().record_call(t);self.parent_calls.append(self.calls[-1]);self.parent_obs.append(self.observations[-1])
        if t==ENTRY:
            assert self.calls[-1]==(ENTRY,());home=self.r[29]
            self.active={'return':self.r[31],'home':home,'frame':bytes(self.memory[home+j] for j in range(16,120)),
                'gp':self.r[:],'fp':self.f[:],'calls':len(self.calls),'obs':len(self.observations),'expected':reference(self.memory,self.c,self.addresses)}
            self.root_entries+=1
    def hook(self,t):
        if self.active is None:return super().hook(t)
        full=self.calls;self.calls=full[self.active['calls']:]
        try:Machine.hook(self,t)
        finally:self.calls=full
    def child_return(self):
        a=self.active;memory,calls,obs=a['expected']
        assert public_bytes(self.memory,self.c,self.addresses)==public_bytes(memory,self.c,self.addresses)
        assert self.calls[a['calls']:]==calls and self.observations[a['obs']:]==obs
        assert self.r[16:24]==a['gp'][16:24] and self.r[26:]==a['gp'][26:] and self.f[20:]==a['fp'][20:]
        assert bytes(self.memory[a['home']+j] for j in range(16,120))==a['frame']
        self.boundaries.append(tuple(calls));self.active=None
def parent_reference(memory,c,parameters):
    pattern,mode=parameters[2],parameters[5]
    text=textwrap.dedent(inspect.getsource(driver.reference));needle='        if effects(memory,target,args,counts[target],mode):actions.append((target,counts[target],mode))'
    assert text.count(needle)==1
    replacement='        if target==ROOT_ENTRY:\n            memory,_,_=root_reference(memory,root_case)\n'+needle
    ns=dict(driver.__dict__,ROOT_ENTRY=ENTRY,root_reference=reference,root_case=c)
    exec(compile(text.replace(needle,replacement),'<unchanged-driver-reference-with-semantic-root-call>','exec'),ns)
    return ns['reference'](memory,pattern,mode,c.phase)
def observable(m):
    return(driver.public(m.memory),m.r,m.f[20:],m.parent_calls,m.parent_obs,m.driver_counts,m.driver_actions,m.caller_trace,m.boundaries)
def cases():
    yield Case(6000,1,0,0),(1,0,1,128,0,0,0)
    yield Case(6001,0,0,8),(1,0,0,0,1,0)
    yield Case(6002,1,0,0),(1,0,0,1,0,0)
    yield Case(6003,0,0,8),(1,0,0,0,0,0,1)
    for seed in range(256):
        c=Case(seed,seed&1,(seed//2)%4,(seed&1)*8,int(seed%64==0),seed%8)
        yield c,(1,(-1,0,1,3)[(seed//4)%4],seed%4,(0,1,128,255)[(seed//16)%4],0,(seed//3)%10)
    for seed in range(32):yield Case(300+seed,seed&1,0,(seed&1)*8),(2,0,seed%4,0,(0,1,128,255)[seed//8],(0,8,9)[seed%3])
    for code in(-32768,-1,0,3,32767,4):
        for pattern in range(4):yield Case(400+pattern,0,0,(pattern&1)*8),(code,0,pattern,0,0,0)
def execute(words,c,parameters,parent=PWORDS):
    m=Parent(words,c,parameters,parent);halt=False
    try:m.run()
    except driver.HaltBoundary:halt=True
    assert m.active is None;return m,halt
def main():
    dest=O/'callers-v64.json';assert not dest.exists();programs=streams();coverage=set();children=[set(),set(),set()];count=entries=halts=0;last=time.monotonic()
    for c,parameters in cases():
        models=[];outcomes=[]
        for j,words in enumerate(programs):
            m,halt=execute(words,c,parameters);models.append(m);outcomes.append(halt);coverage|={p for p in m.visits if PARENT<=p<PARENT+1648};children[j]|={p for p in m.visits if ENTRY<=p<ENTRY+4*len(words)}
        expected,calls,obs,returns,actions,result,halt=parent_reference(models[0].initial,c,parameters)
        for m in models:
            assert driver.public(m.memory)==driver.public(expected),('Full driver public RAM',c,parameters)
            assert (m.parent_calls,m.parent_obs,m.driver_actions)==(calls,obs,actions),('Driver provider boundary',c,parameters)
            assert (m.r[2]==result if not halt else True) and (m.root_entries==sum(t==ENTRY for t,_ in calls))
        assert outcomes==[halt]*3 and observable(models[0])==observable(models[1])==observable(models[2]),('Caller continuation state',c,parameters)
        assert models[0].memory==models[2].memory and models[0].r==models[2].r
        count+=1;entries+=models[0].root_entries;halts+=halt
        if time.monotonic()-last>10:print(json.dumps(dict(parent_cases=count,root_entries=entries)),flush=True);last=time.monotonic()
    missing=[i for i in range(412) if PARENT+4*i not in coverage]
    assert not missing,('Unvisited parent words',missing)
    controls=[];c=Case(0,1,0,0,1,0);params=(1,1,0,0,0,0)
    for label,index,mask in(('wrong-timer',114,1),('wrong-saved-restore',125,1<<16)):
        changed=list(programs[1]);changed[index]^=mask
        try:
            m,_=execute(changed,c,params);expected,*_=parent_reference(m.initial,c,params);assert driver.public(m.memory)==driver.public(expected)
        except (AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective connected child control',label))
    parent=list(PWORDS);parent[316]=parent[318]
    m,_=execute(programs[0],c,params,tuple(parent));assert m.root_entries==0;expected,*_=parent_reference(m.initial,c,params)
    assert driver.public(m.memory)!=driver.public(expected);controls.append('skipped-expiration-call')
    result=dict(passed=True,cases=count,executions=count*3,complete_parent_words=412,parent_words_visited=len(coverage),root_words_visited=list(map(len,children)),root_entries=entries,shutdown_halt_prefixes=halts,
      full_parent_public_RAM_and_provider_transcript_reference_checked=True,actual_void_call_boundary_and_continuation_equal=True,
      child_entry_saved_GP_FP_and_104_byte_live_parent_frame_checked=True,original_normalized_complete_memory_and_GP_equal=True,
      raw_private_frame_layout_unobserved=True,effective_controls=controls,other_driver_providers_remain_bounded_contracts=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
