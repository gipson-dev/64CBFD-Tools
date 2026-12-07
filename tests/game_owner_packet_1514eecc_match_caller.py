"""Complete original109-word parent with the target in each selected route."""
from tools.tests.game_owner_packet_1514eecc_match_guest import *
from dataclasses import replace
from unittest.mock import patch
from tools.tests import game_owner_action_dispatch_1514d15c_guest as parent
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
PARENT=0x1514d15c
class BoundaryCode(TrackedCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:self.owner.root_return()
        return super().__getitem__(pc)
class Connected(parent.Machine):
    def __init__(self,words,child,c,pc,memory,poison):
        extra=connected();extra.update(zip(range(ENTRY,ENTRY+580,4),child))
        super().__init__(words,c,memory,connected=extra);self.parent_case=c;self.leaf_case=replace(pc,phase=c.phase-72);self.snapshots=[];self.copies=[];self.active=None;self.entries=[];self.poison=poison;self.code=BoundaryCode(self.code,self)
    def record_call(self,t):
        if t==ENTRY:
            assert self.active is None and self.arguments(1)==(OWNER,)
            args=tuple(self.arguments(1));self.calls.append((t,args));self.events.append(('CALL',t,args));self.entries.append(args);self.callback_ordinal+=1
            self.active=dict(wanted=reference(self.memory,self.leaf_case),call=len(self.calls),snapshot=len(self.snapshots),copy=len(self.copies),g=self.r[:],f=self.f[:],return_pc=self.r[31]);return
        if t in(CREATE,ATTACH,ALLOC,FACTORY,FORWARD,BASE,COPY):
            c=self.c;self.c=self.leaf_case
            try:return Machine.record_call(self,t)
            finally:self.c=c
        return super().record_call(t)
    def hook(self,t):
        if t in(CREATE,ATTACH,BASE):
            c=self.c;self.c=self.leaf_case
            try:return Machine.hook(self,t)
            finally:self.c=c
        return super().hook(t)
    def root_return(self):
        a=self.active;wanted,calls,snaps,copies=a['wanted'];assert public(self.memory,self.leaf_case)==public(wanted,self.leaf_case)
        assert self.calls[a['call']:]==calls and self.snapshots[a['snapshot']:]==snaps and self.copies[a['copy']:]==copies
        assert self.r[16:24]==a['g'][16:24]and self.r[26:]==a['g'][26:]and self.f[20:]==a['f'][20:]
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+r*0x10001)for r in range(20)];self.hi,self.lo,self.condition=self.poison,U(~self.poison),True;self.active=None
def initial(c,pc):
    m=fixture(replace(pc,phase=c.phase-72));m.update(parent.fixture(c));m[OWNER+59]=pc.identity&255;put(m,parent.TABLE+4*28,ENTRY);return m
def expected(memory,c,pc,poison):
    old=parent.effect;groups=[];snapshots=[];copies=[];leaf=replace(pc,phase=c.phase-72)
    def service(m,case,t,args,*rest):
        if t!=ENTRY:return old(m,case,t,args,*rest)
        assert args==(OWNER,);changed,calls,snaps,cp=reference(m,leaf);m.clear();m.update(changed);groups.append(calls);snapshots.extend(snaps);copies.extend(cp);return poison
    with patch.object(parent,'effect',service):pub,calls,value=parent.reference(memory,c)
    expanded=[];it=iter(groups)
    for t,a in calls:
        expanded.append((t,a))
        if t==ENTRY:expanded.extend(next(it))
    assert next(it,None)is None;return pub,expanded,value,snapshots,copies
def canonical(m):return(parent.public(m.memory,m.parent_case),m.calls,m.r[2],m.snapshots,m.copies)
def main():
    p=O/'caller-v33.json';assert not p.exists()and json.loads((O/'guest-v27.json').read_bytes())['passed']
    programs=streams();before=payload(O/'baseline-v24-generated.o','func_1514D15C');after=payload(O/'selected-v24-generated.o','func_1514D15C');assert before==after
    literal=tuple(bound_blob(*before,SYMBOLS));assert literal==struct.unpack('>109I',(O/'interfaces-v2/func_1514D15C.bin').read_bytes());words=tuple(bound_blob(*before,parent.symbols()))
    rows=[]
    for flags,selectors,outcome,mut,poison in itertools.product((0,1,2,3,4,5,6,7,255),((0,0,0),(28,0,0),(0,28,0),(0,0,28),(28,28,28)),(0,1),(0,7),(0,0xffffffff)):
        c=parent.Case(flags=flags,selectors=selectors,effects=outcome,enable=outcome,phase=8*outcome,seed=outcome);pc=Case(identity=255*outcome,created=CREATED if outcome else 0,success=outcome,mutation=mut,seed=13*outcome);rows.append((c,pc,poison))
    for index,gate,enabled in itertools.product((-2,0,3),(0,1),(0,1)):rows.append((parent.Case(index=index,gate=gate,enable=enabled,flags=0,effects=2),Case(),0))
    rows.append((parent.Case(flags=3,selectors=(0,0,0),absent=1,effects=0),Case(),0))
    seen=set();child_seen=set();runs=entries=0;routes=set()
    for i,(c,pc,poison)in enumerate(rows):
        memory=initial(c,pc);want=expected(memory,c,pc,poison);models=[]
        for child in programs:
            m=Connected(words,child,c,pc,memory,poison).run();assert m.active is None
            assert canonical(m)==want,('parent reference',i,c,pc,poison)
            assert all(m.r[r]==m.before[r]for r in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
            models.append(m);runs+=1;entries+=len(m.entries);seen|={p for p in m.visits if PARENT<=p<PARENT+436};child_seen|={p for p in m.visits if ENTRY<=p<ENTRY+580}
        assert parent.state(models[0])==parent.state(models[2]);routes|={j for j,v in enumerate(c.selectors)if v==28 and models[0].entries}
        if i%100==0:print(json.dumps(dict(caller_cases=i+1,total=len(rows))),flush=True)
    assert len(seen)==109 and len(child_seen)==145 and routes=={0,1,2},(len(seen),len(child_seen),routes)
    c=parent.Case(flags=7,selectors=(28,28,28));pc=Case();memory=initial(c,pc);want=expected(memory,c,pc,0xffffffff);controls=[]
    for label in('wrong-slot','missing-route'):
        bad=dict(memory)
        if label=='wrong-slot':put(bad,parent.TABLE+28*4,parent.CB+28*32)
        else:bad[parent.THIRD+1]=0
        m=Connected(words,programs[0],c,pc,bad,0xffffffff).run();assert canonical(m)!=want;controls.append(label)
    q=dict(passed=True,cases=len(rows),executions=runs,connected_root_entries=entries,all109_parent_and145_child_words_visited=True,
           actual_slot28_and_original_parent_object_pinned=True,original_and_selected_parent_complete_payload_and_bindings_identical=True,
           all_three_selected_routes_under_controlled_classifier_contracts=True,actual_unmodified_classifier_reachability_not_claimed=True,
           root_argument_counts=[16,3,7],all212_escaped_bytes_observed_at_root_return=True,all_volatile_GP_FP_HILO_return_values_poisoned=True,
           complete_original_normalized_parent_states_equal=True,raw_public_calls_and_live_record_contracts_equal=True,
           full_parent_GP_FP_liveness_reused='interfaces-v2.json',initial_constructor_attach_classifier_and_base_engine_are_typed_opaque=True,effective_controls=controls,
           source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
