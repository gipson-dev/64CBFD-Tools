"""Actual-access and missing-storage faults, with literal normalized parity."""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from dataclasses import replace
import json,sys
root=target_packet.ROOT;out=target_packet.OUT
from tools.tests import game_coordinate_bounds_update_15039ed0_reference as g
from tools.tests.game_coordinate_bounds_update_15039ed0_proof import programs
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits

def state(m):return(m.memory,m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.all_accesses)
def effects(m):return(m.memory,m.calls,m.r[2],m.fcsr,m.fp_events,m.hi,m.lo,tuple(m.r[i]for i in(*range(16,24),26,27,28,29,30,31)))

def main():
    target_packet.prepare()
    original,raw,projected=programs();normalized={g.LOOKUP:original[g.LOOKUP]}
    for address in(g.PROVIDER,g.WRAPPER):
        blob,refs=payload(out/'pair-pad-probe/proposed-generated.o',g.FN[address]);syms={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr}
        normalized[address]=bound_blob(blob,refs,syms);assert normalized[address]==original[address]
    groups=trace_differences=0
    cases=[]
    for mode,obj in[(0,0),(0,1),(0,2),(1,1),(2,1)]:
        for x,y in[(-14.,25.),(7.,-5.),(12.,23.)]:
            for outputs in(False,True):cases.append(g.Case(mode=mode,object_state=obj,x=bits(x),y=bits(y),outputs=outputs,phase=8*(obj%2),fcsr=obj%4))
    cases +=[g.Case(mode=m,alias=a,x=bits(7.),y=bits(-5.),seed=a,fcsr=a%4)for m in(0,1,2)for a in(3,4,6,9)]
    for entry in(g.PROVIDER,g.WRAPPER):
        for c in cases:
            if entry==g.PROVIDER and c.mode!=0:continue
            complete=g.Oracle(entry,c,original).run()
            for cut in range(complete.all_accesses):
                models=[]
                for program in(original,raw,projected,normalized):
                    m=g.Oracle(entry,c,program);m.cut=cut
                    try:m.run()
                    except AccessBoundary:pass
                    else:raise AssertionError(('Actual access cut did not fire',entry,cut))
                    assert m.all_accesses==cut;models.append(m)
                a,b,p,n=models;assert state(a)==state(n),('Literal normalized fault state',hex(entry),c,cut)
                assert effects(a)==effects(b)==effects(p),('Raw/projected fault effects',hex(entry),c,cut)
                trace_differences+=int(a.trace!=b.trace);groups+=1
    storage=[];gates=[]
    for entry,c,which,expect_fault in[
        (g.PROVIDER,g.Case(object_state=0),'object-category',False),
        (g.WRAPPER,g.Case(mode=1),'object-slot',False),
        (g.PROVIDER,g.Case(object_state=1),'object-slot',True),
        (g.PROVIDER,g.Case(object_state=1),'object-category',True),
        (g.WRAPPER,g.Case(mode=1),'first-coordinate',True),
        (g.WRAPPER,g.Case(mode=1,x=bits(7.),y=bits(-5.)),'bounds-upper-second',True),
        (g.WRAPPER,g.Case(mode=1,x=bits(7.),y=bits(-5.)),'bounds-margin-second',True),
        (g.WRAPPER,g.Case(mode=1,outputs=False),'outputs',False),
        (g.WRAPPER,g.Case(mode=1,outputs=True),'outputs',True)]:
        x,y,ox,oy=g.pointers(entry,c);table=g.active_table(entry,c)
        address={'object-slot':g.U(g.SLOTS+c.index*812),'object-category':g.OBJECT+44,
                 'first-coordinate':x,'bounds-upper-second':table+8,'bounds-margin-second':table+20,
                 'outputs':g.VALUES+16}[which]
        models=[];outcomes=[]
        for program in(original,raw,projected,normalized):
            m=g.Oracle(entry,c,program)
            for i in range(4):m.memory.pop(address+i,None)
            fault=False
            try:m.run()
            except AssertionError as error:
                assert error.args and isinstance(error.args[0],tuple)and error.args[0][0]in('unmapped read','unmapped store'),str(error)
                fault=True
            outcomes.append(fault);models.append(m)
        assert outcomes==[expect_fault]*4,(which,outcomes)
        assert state(models[0])==state(models[-1])
        assert effects(models[0])==effects(models[1])==effects(models[2]),which
        (storage if expect_fault else gates).append(dict(root=g.FN[entry],storage=which,expected_actual_fault=expect_fault))
    q=dict(actual_access_fault_groups=groups,executions=groups*4,
           actual_fault_counter_and_original_normalized_literal_complete_states_equal=True,
           raw_projected_full_memory_calls_machine_return_FP_FCSR_preserved_GPR_fault_effects_equal=True,
           raw_access_order_prefix_differences=trace_differences,
           raw_literal_scratch_GPR_FPR_EPC_or_read_order_equality_claimed=False,
           required_storage_fault_groups=len(storage),missing_storage_gate_success_groups=len(gates),storage=storage,gates=gates,
           source_installed=target_packet.installed(),matching_credit=0)
    (out/'pair-fault-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
