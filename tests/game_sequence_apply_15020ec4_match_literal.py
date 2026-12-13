"""Actual access cuts and binary-only private descriptor/value/gate aliases."""
from tools.tests.game_sequence_apply_15020ec4_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(words,c,cut=None,alias=None):
    initial=fixture(c)
    if alias is not None:
        table,delta=alias;put(initial,table+4*c.group,STACK+c.phase+delta)
    m=Oracle(words,initial,c);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.trace,m.current_pc,m.delay_of,f)
def main():
    dest=O/'literal-v23.json';assert not dest.exists();truth,_=roots();fitted=tuple(bound_blob(*payload(O/'selected-v21-generated.o',FN),SYMBOLS));assert truth==fitted
    cuts=aliases=0;outcomes={};chosen=(Case(count=0),Case(seed=1,count=1,kind=1,submode=3,cached=255,pattern=6),Case(seed=1,count=1,kind=3,pattern=3),Case(seed=1,count=1,kind=5,pattern=1))
    for c in chosen:
        complete,f=execute(truth,c);assert f is None;total=complete.all_accesses
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    for phase,table,delta in itertools.product((0,8),(0x800C35F0,0x800C3958,0x800C35D0,0x800C35C8),range(-200,24,8)):
        c=Case(seed=1,count=1,kind=1,submode=1,pattern=3,phase=phase);a,af=execute(truth,c,alias=(table,delta));b,bf=execute(fitted,c,alias=(table,delta));assert state(a,af)==state(b,bf),(phase,hex(table),delta)
        label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,private_descriptor_value_and_two_gate_aliases=aliases,private_alias_outcomes=outcomes,all_private_aliases_binary_only=True,raw_complete_fault_state_or_portable_C_private_alias_parity_not_claimed=True,frame=200,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
