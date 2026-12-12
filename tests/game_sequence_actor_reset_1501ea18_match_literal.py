"""Check actual access cuts and literal private-frame camera aliases."""
from tools.tests.game_sequence_actor_reset_1501ea18_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(ws,c,cut=None,alias=None):
    m=Oracle(ws,fixture(c),c);m.cut=cut
    if alias is not None:
        camera=STACK+c.phase+alias-0x300;source=bytes(m.memory[CAMERA+i]for i in range(0x400));m.memory.update({camera+i:v for i,v in enumerate(source)});put(m.memory,GLOBAL_CAMERA,camera)
    failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as error:failure=(type(error).__name__,str(error))
    return m,failure
def state(m,failure):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.packets,m.trace,m.current_pc,m.delay_of,failure)
def main():
    dest=O/'literal-v22.json';assert not dest.exists();original,raw,fitted=roots();cuts=aliases=0;outcomes={}
    selected=(Case(disabled=1,phase_flag=1,group_skip=1,pattern=0),Case(parameter_a=0x3F000000,parameter_b=0xBF800000,cursor=19,pattern=1),Case(mode=7,pattern=5,cursor=19,phase=8),Case(skip=1,pattern=2),Case(parameter_a=0x7F812345,parameter_b=0x7FC12345,pattern=4))
    for c in selected:
        full,failure=execute(original,c);assert failure is None
        for cut in range(full.all_accesses+1):
            machines=[execute(ws,c,cut)for ws in(original,raw,fitted)];a,af=machines[0]
            assert all(state(m,f)==state(a,af)for m,f in machines[1:]),(c,cut)
            if cut<full.all_accesses:assert af is not None and af[0]=='AccessBoundary';cuts+=1
    for phase,delta in itertools.product((0,8),range(-80,40,4)):
        c=Case(seed=9,phase=phase);a,af=execute(original,c,alias=delta);b,bf=execute(fitted,c,alias=delta);assert state(a,af)==state(b,bf),(phase,delta)
        key='return'if af is None else af[0];outcomes[key]=outcomes.get(key,0)+1;aliases+=1
    row=dict(passed=True,selected_full_runs=len(selected),fired_own_data_access_cuts=cuts,original_raw_and_fitted_complete_cut_states_equal=True,binary_only_private_frame_camera_aliases=aliases,camera_position_fields_overlap_live_frame_and_homes=True,camera_base_shift=-768,alias_outcomes=outcomes,private_aliases_original_fitted_literal_only=True,interrupts_and_instruction_prefixes_between_pair_not_claimed=True,portable_C_private_alias_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
