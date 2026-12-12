"""Exercise actual fitted cut states, private output aliases and indeterminate locals."""
from tools.tests.game_sequence_samples_1501f72c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def execute(words,c,cut=None,delta=None,return_word=None,selected_word=None):
    home=STACK+c.phase;memory=fixture(c)
    if return_word is not None:put(memory,home-16,return_word)
    if selected_word is not None:put(memory,home-4,selected_word)
    arguments=None if delta is None else(c.index,c.time,home+delta,c.group)
    m=Oracle(words,memory,c,arguments=arguments);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as error:failure=(type(error).__name__,str(error)[:1000])
    return m,failure

def state(m,failure):
    return m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,failure

def main():
    dest=O/'literal-v20.json';assert not dest.exists();original,raw,fitted=roots()
    chosen=(Case(seed=1),Case(seed=2,flag=1),Case(seed=3,time=0x7FC12345,pattern=1),Case(seed=4,flag=0xFFFF,mode=7),Case(seed=5,alias=2,mode=2,phase=8),Case(seed=6,count=65535,time=bits(1.5),phase=8))
    cuts=aliases=undefined=zero=0;outcomes={}
    for c in chosen:
        full,error=execute(original,c);assert error is None
        for cut in range(full.all_accesses+1):
            a,af=execute(original,c,cut=cut);b,bf=execute(fitted,c,cut=cut)
            assert state(a,af)==state(b,bf),(c,cut,'literal access state')
            if cut<full.all_accesses:assert af is not None and af[0]=='AccessBoundary';cuts+=1
    for phase,flag,delta in itertools.product((0,8),(0,1),range(-136,120,4)):
        c=Case(seed=9,phase=phase,flag=flag,mode=0);a,af=execute(original,c,delta=delta);b,bf=execute(fitted,c,delta=delta)
        assert state(a,af)==state(b,bf),(phase,flag,delta,'private output alias')
        key='return'if af is None else af[0];outcomes[key]=outcomes.get(key,0)+1;aliases+=1
    values=(0,1,0xDEADBEEF,0xFFFFFFFF,0x7FC12345,0x80000000)
    for phase,flag,value in itertools.product((0,8),(1,0xFFFF),values):
        c=Case(seed=17,phase=phase,flag=flag);a,af=execute(original,c,return_word=value);b,bf=execute(fitted,c,return_word=value)
        assert af is None and state(a,af)==state(b,bf)and a.r[2]==value,(phase,flag,value,'literal private return');undefined+=1
    for phase,flag,value in itertools.product((0,8),(0,1),(0,1,7)):
        c=Case(seed=23,count=0,phase=phase,flag=flag);a,af=execute(original,c,selected_word=value);b,bf=execute(fitted,c,selected_word=value)
        assert af is None and state(a,af)==state(b,bf)and read(a.memory,FRAME)==value,(phase,flag,value,'zero-count private selected key');zero+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_full_literal_states_equal=True,raw_complete_access_prefix_parity_not_claimed=True,actual_private_output_aliases=aliases,private_alias_outcomes=outcomes,literal_uninitialized_linear_return_cases=undefined,literal_zero_count_selected_key_cases=zero,linear_return_incoming_SP_offset=-16,zero_count_selected_incoming_SP_offset=-4,private_matrix_incoming_SP_offset=-64,all_private_alias_and_indeterminate_probes_binary_only=True,no_portable_C_native_or_hardware_claim_for_these_probes=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
