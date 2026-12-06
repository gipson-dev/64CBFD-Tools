"""Complete 43-word frame-layer caller and actual slot-seven dispatch."""
from pathlib import Path
from dataclasses import replace
import itertools,json,struct,sys
from tools.experiments import game_activity_tile_origin_150df920_match as p;from tools.tests import game_activity_tile_origin_150df920_models as g
from tools.tests.test_game_character_effect_pair import WindowCode
CALLER,RETURN,TABLE=0x151749f8,0x15174a58,0x8008cd04
CTX,CONTEXT,GATE,PHASE=p.SYMBOLS['D_800B0DF0'],0x60000,p.SYMBOLS['D_800BE616'],p.SYMBOLS['D_800CBD4E']
PREP,REGION,UPDATE,POST1,POST2=tuple(p.SYMBOLS[n] for n in ('func_15165F70','func_15195FF0','func_1510C8A8','func_1517DE5C','func_151880C0'))
ARITY={PREP:0,REGION:2,UPDATE:0,POST1:0,POST2:0}
def effect(m,c,t,ordinal):
    g.put(m,g.MARK+4,g.read(m,g.MARK+4)+1)
    if t==PREP and c.mutation&2:g.put(m,g.LIST,g.ALT);g.put(m,g.LIST+4,g.ALT+8*len(g.command_words(c)))
    if t in (POST1,POST2) and c.mutation&8:g.put(m,g.DELTA,g.U(c.delta+ordinal))
def fixture(c,selector,gate):
    m=g.fixture(c)
    for a,n in ((CTX-4,12),(CONTEXT-4,40),(GATE-4,12),(PHASE-4,12),(TABLE,112)):
        for j in range(n):m[a+j]=(j*3+c.seed)&255
    for j,b in enumerate((p.O/'original-table.bin').read_bytes()):m[TABLE+j]=b
    g.put(m,CTX,CONTEXT);m[CONTEXT+11]=selector;m[GATE]=gate;g.put(m,PHASE,0xffe1,2);g.put(m,g.MARK+4,0);return m
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];csr=g.initial_csr(c)
    def service(t,args=()):
        nonlocal csr
        calls.append((t,tuple(map(g.U,args))));obs.append((g.public(m,c),csr));effect(m,c,t,len(calls));csr=g.provider_csr(c,100+len(calls))
    service(PREP);service(REGION,(g.read(m,g.LIST),g.read(m,g.LIST+4)));service(UPDATE)
    if m[g.read(m,CTX)+11]:
        assert m[g.read(m,CTX)+11]==7
        calls.append((g.ENTRY,(g.U(c.view),)));obs.append((g.public(m,c),csr));m,_,_,_,csr=g.reference(m,replace(c,entry_csr=csr))
    if not m[GATE]:service(POST1);service(POST2)
    g.put(m,PHASE,g.read(m,PHASE,2)+(g.read(m,g.DELTA)<<6),2);return m,calls,obs,csr
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
class Machine(g.Machine):
    def __init__(self,parent,body,c,initial,poison,raw):
        connected=dict(zip(range(g.ENTRY,g.ENTRY+688,4),body))
        super().__init__(parent,c,raw=raw,memory=initial,entry=CALLER,args=(0x12345678,g.U(c.view)),connected=connected)
        self.base_c=c;self.in_child=False;self.parent_calls=[];self.parent_observations=[];self.poison=poison;self.children=0;self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if self.in_child:return super().record_call(t)
        if t==g.ENTRY:
            args=(self.r[4],);assert args==(g.U(self.c.view),)
            self.parent_calls.append((t,args));self.parent_observations.append((g.public(self.memory,self.c),self.fcsr))
            self.in_child=True;self.child_regs=self.r[:];self.child_f=self.f[:];self.child_start=len(self.calls);self.obs_start=len(self.observations);self.fp_start=len(self.fp_events);self.provider_count=0
            self.c=replace(self.base_c,entry_csr=self.fcsr);self.child_reference=g.reference(dict(self.memory),self.c);return
        assert t in ARITY,hex(t);args=tuple(map(g.U,self.arguments(ARITY[t])));self.parent_calls.append((t,args));self.parent_observations.append((g.public(self.memory,self.c),self.fcsr))
    def hook(self,t):
        if self.in_child:return super().hook(t)
        assert t in ARITY;ordinal=len(self.parent_calls);effect(self.memory,self.c,t,ordinal)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.fcsr=g.provider_csr(self.c,100+ordinal);self.condition=bool(self.fcsr&0x800000)
    def finish_child(self):
        expected,calls,obs,events,csr=self.child_reference
        assert self.calls[self.child_start:]==calls and self.observations[self.obs_start:]==obs and self.fp_events[self.fp_start:]==events
        assert g.public(self.memory,self.c)==g.public(expected,self.c) and self.fcsr==csr
        assert self.r[29]==self.child_regs[29] and self.r[16:24]==self.child_regs[16:24] and self.r[28:31]==self.child_regs[28:31] and self.f[20:]==self.child_f[20:]
        self.r[2]=self.poison;self.c=self.base_c;self.in_child=False;self.children+=1
def main():
    parent=struct.unpack('>43I',(p.O/'original-caller.bin').read_bytes());bodies=g.streams();seen=set();count=children=0
    for selector,gate,view,rm,phase,poison in itertools.product((0,7),(0,1),(0,1,0xffffffff),range(4),(0,8),(0,0xffffffff)):
        c=g.Case(view=view,actors=rm,layout=rm,seed=rm+gate*4,phase=phase,mutation=(rm+gate*4)%16,rm=rm,delta=(1,255,0xffffffff,0x80000000)[rm]);initial=fixture(c,selector,gate);expected,calls,obs,csr=reference(initial,c)
        states=[]
        for i,body in enumerate(bodies):
            q=Machine(parent,body,c,initial,poison,i==1).run();assert not q.in_child
            assert (q.parent_calls,q.parent_observations)==(calls,obs)
            assert g.public(q.memory,c)==g.public(expected,c) and q.fcsr==csr
            assert q.r[29]==g.home(c) and q.r[16:24]==q.before[16:24] and q.r[28:]==q.before[28:] and q.f[20:]==q.before_f[20:]
            seen|=q.visits&set(range(CALLER,CALLER+172,4));states.append(q)
        a,b,n=states;assert (a.memory,a.r,a.f,a.fcsr,a.trace)==(n.memory,n.r,n.f,n.fcsr,n.trace);count+=1;children+=a.children
    assert len(seen)==43
    row=dict(cases=count,executions=count*3,child_invocations=children*3,complete_original_caller_words=43,all_original_caller_words_reached=True,actual_table_slot=7,zero_selector_skips_callback=True,incoming_A1_to_single_child_A0_and_void_return=True,callback_result_poison_values=[0,0xffffffff],both_post_update_gate_paths_and_wrapping_phase=True,pre_provider_list_reselection_and_live_post_delta=True,all_child_public_call_observations_and_ABI_verified=True,raw_normalized_original_parent_state_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
