"""Actual access cuts and binary-only private table/point-key aliases."""
from tools.tests.game_segment_cache_15020878_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(words,c,cut=None,delta=None,key_alias=0):
    initial=fixture(c)
    if delta is not None:
        p=STACK+c.phase+delta
        if key_alias==2:
            # Actual stack bits at this address may subsequently be replaced by
            # the prologue, captures or coordinate helper. This is binary only.
            put(initial,0x800C3868+120*c.group+4*c.index,p)
        else:put(initial,RECORDS+2048*c.group+64*c.index+(56 if key_alias==1 else 4),p)
    m=Oracle(words,initial,c);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.trace,m.current_pc,m.delay_of,f)
def main():
    dest=O/'literal-v27.json';assert not dest.exists();truth,_=roots();fitted=tuple(bound_blob(*payload(O/'selected-v25-generated.o',FN),SYMBOLS));assert truth==fitted
    cuts=aliases=0;outcomes={};chosen=(Case(1,0),Case(2,2,0,1),Case(3,2,1,0))
    for c in chosen:
        complete,f=execute(truth,c);assert f is None;total=complete.all_accesses
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
            if cut and cut%500==0:print(json.dumps(dict(case=c.__dict__,access_cut=cut,of=total)),flush=True)
    for phase,flag,delta,key_alias in itertools.product((0,8),(0,1),range(-288,20,8),(0,1,2)):
        c=Case(9,2,0,flag,0,0,phase);a,af=execute(truth,c,delta=delta,key_alias=key_alias);b,bf=execute(fitted,c,delta=delta,key_alias=key_alias);assert state(a,af)==state(b,bf),(phase,flag,delta,key_alias)
        label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,actual_private_item_input_sample_output_and_key_input_aliases=aliases,private_alias_outcomes=outcomes,all_private_alias_probes_binary_only=True,raw_complete_fault_state_or_portable_C_private_alias_parity_not_claimed=True,frame=288,escaped_private_matrix_entry_SP_offset=-56,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
