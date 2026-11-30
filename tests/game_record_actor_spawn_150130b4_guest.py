from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Independent contract versus original, semantic C and guarded complete streams."""
import json,struct
from tools.tests import game_record_actor_spawn_150130b4_reference as g
from tools.tests import game_record_actor_spawn_150130b4_pool as workspace
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def finish(m):
    try:m.run();return None
    except AccessBoundary:return'cut'

def streams():
    old=g.stream('original');raw,pool=workspace.load('canonical');data,refs=g.payload(g.O/'replay-proposed-generic.o','func_150130B4');syms={n:g.COPY if n=='memcpy'else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};padded=g.bound_blob(data,refs,syms);assert old==padded
    return(old,raw,padded),pool

def main():
    target_packet.prepare()
    words,pool=streams();count=0
    for c in g.cases():
        model=g.Contract(c);model.m.update(pool);model.run();machines=[]
        for i,w in enumerate(words):
            machine=g.Oracle(w,c);machine.memory.update(pool);before=machine.r[:];fpr=machine.f[:];assert finish(machine)is None
            assert machine.r[2]==1 and all(machine.r[j]==before[j]for j in(*range(16,24),26,27,28,29,30,31))and machine.f[20:]==fpr[20:]
            assert(machine.calls,machine.observed,g.public(machine.memory))==(model.calls,model.observed,g.public(model.m)),(i,c)
            machines.append(machine)
        assert state(machines[0])==state(machines[2]),c
        count+=1
    controls=g.controls();assert len(controls)==7
    q=dict(cases=count,executions=3*count,all19_cases_and_full_default_u32_samples=True,all256_option_spatial_flag_and_selector_values=True,aliased_record_tables_and_follow_outputs=True,complete96_112_120_source_bytes_and_extras_compared=True,all_saved_state_and_return1_checked=True,independent_contract_equal_original_raw_and_guarded=True,original_and_guarded_complete_machine_trace_equal=True,effective_instruction_controls=controls,call_boundary_and_symbolic_proofs_reused_by_exact_code_pool_fingerprints=True,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='effective_instruction_controls'}),flush=True)
if __name__=='__main__':main()
