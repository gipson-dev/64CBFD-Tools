"""Compare normalized literal memory/access prefixes and binary-only private aliases."""
from tools.tests.game_record_motion_emitter_15008bf0_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def run(words,c,cut=None,alias=None):
    memory=fixture(c);m=Machine(words,memory,c);m.cut=cut
    if alias is not None:
        owner=STACK+c.phase+alias;packet=bytes(m.memory[OWNER+i] for i in range(60));m.memory.update({owner+i:v for i,v in enumerate(packet)});m.r[4]=owner
    failure=None
    try:m.run()
    except (AccessBoundary,AssertionError,KeyError,ValueError,OverflowError) as error:failure=(type(error).__name__,str(error))
    return m,failure
def state(m,failure):return m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.observations,m.call_wires,m.trace,m.current_pc,m.delay_of,failure
def main():
    dest=O/'literal-v34.json';assert not dest.exists();original,raw,fitted=roots();assert original==fitted
    corpus=tuple(cases());selected=(corpus[0],corpus[100],corpus[-1]);cuts=0;aliases=0;failure_kinds={}
    for c in selected:
        first,failure=run(original,c);assert failure is None
        for cut in range(first.all_accesses+1):
            a,af=run(original,c,cut);b,bf=run(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<first.all_accesses:assert af is not None and af[0]=='AccessBoundary';cuts+=1
    for phase,delta in itertools.product((0,8),range(-144,36,4)):
        c=replace(corpus[0],phase=phase);a,af=run(original,c,alias=delta);b,bf=run(fitted,c,alias=delta)
        assert state(a,af)==state(b,bf),(phase,delta)
        key='return' if af is None else af[0];failure_kinds[key]=failure_kinds.get(key,0)+1;aliases+=1
    row=dict(passed=True,literal_streams_identical=True,complete_selected_runs=3,fired_instruction_access_cuts=cuts,private_frame_and_home_alias_cases=aliases,alias_outcomes=failure_kinds,complete_RAM_GPR_FPR_HILO_conditions_events_calls_traces_and_fault_state_equal=True,aliases_and_fault_prefixes_binary_only=True,portable_C_private_alias_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
