"""Literal access-prefix and private output-alias qualification; binary only."""
from tools.tests.game_sequence_position_1501fc8c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(ws,c,cut=None,alias=None):
    m=Oracle(ws,fixture(c),c);m.cut=cut
    if alias is not None:
        which,delta=alias;pointer=STACK+c.phase+delta
        if which<2:m.r[6+which]=pointer
        else:put(m.memory,STACK+c.phase+16,pointer)
    failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as error:failure=(type(error).__name__,str(error))
    return m,failure
def state(m,failure):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.logical,m.private,m.wires,m.trace,m.current_pc,m.delay_of,failure)
def main():
    dest=O/'literal-v21.json';assert not dest.exists();original,raw,fitted=roots();cuts=aliases=0;outcomes={}
    selected=(Case(count=0),Case(count=1),Case(flag=1),Case(flag=0),Case(flag=0,begin=0,end=0),Case(flag=1,mode=7,alias=3,phase=8))
    for c in selected:
        full,failure=execute(original,c);assert failure is None
        for cut in range(full.all_accesses+1):
            a,af=execute(original,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf)
            if cut<full.all_accesses:assert af is not None and af[0]=='AccessBoundary';cuts+=1
    for which,phase,delta in itertools.product(range(3),(0,8),range(-128,36,4)):
        c=Case(seed=7,phase=phase);a,af=execute(original,c,alias=(which,delta));b,bf=execute(fitted,c,alias=(which,delta));assert state(a,af)==state(b,bf),(which,phase,delta)
        key='return'if af is None else af[0];outcomes[key]=outcomes.get(key,0)+1;aliases+=1
    row=dict(passed=True,literal_original_and_fitted_streams_identical=True,selected_full_runs=len(selected),fired_own_instruction_access_cuts=cuts,binary_only_private_frame_and_home_aliases=aliases,alias_outcomes=outcomes,all_RAM_GPR_FPR_HILO_condition_events_calls_traces_and_faults_equal=True,portable_C_private_alias_or_fault_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
