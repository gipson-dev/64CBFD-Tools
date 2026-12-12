"""Fire real access cuts and binary-only output aliases across saved state/homes."""
from tools.tests.game_coordinate_window_1501ffe8_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def execute(words,c,cut=None,delta=None):
    home=STACK+c.phase;args=None if delta is None else(home+delta,KEY_PTR,u32(c.frame),u32(c.count))
    m=Oracle(words,fixture(c),c,arguments=args);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as error:failure=(type(error).__name__,str(error)[:1000])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.trace,m.current_pc,m.delay_of,f)
def main():
    dest=O/'literal-v20.json';assert not dest.exists();original,raw,fitted=roots();cuts=aliases=0;outcomes={}
    chosen=(Case(1,0,1),Case(2,0,8),Case(3,1,2),Case(4,1,8),Case(5,7,0xFFFF,phase=8),Case(6,0x80000000,0x7FFFFFFF,phase=8))
    for c in chosen:
        m,f=execute(original,c);assert f is None
        for cut in range(m.all_accesses+1):
            a,af=execute(original,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<m.all_accesses:assert af and af[0]=='AccessBoundary';cuts+=1
    for phase,frame,count,delta in itertools.product((0,8),(0,1),(1,8),range(-8,128,4)):
        c=Case(17,frame,count,phase=phase);a,af=execute(original,c,delta=delta);b,bf=execute(fitted,c,delta=delta)
        assert state(a,af)==state(b,bf),(phase,frame,count,delta)
        k='return'if af is None else af[0];outcomes[k]=outcomes.get(k,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_full_literal_states_equal=True,actual_private_output_aliases=aliases,private_alias_outcomes=outcomes,saved_S0_incoming_SP_offset=-4,key_home_incoming_SP_offset=4,count_home_incoming_SP_offset=12,all_private_alias_probes_binary_only=True,raw_complete_fault_state_or_portable_C_private_alias_parity_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
