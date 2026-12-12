"""Check fitted literal prefixes, private aliases and undefined saved-scene paths."""
from tools.tests.game_sequence_completion_1501e81c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(words,c,cut=None,camera_delta=None,event_delta=None):
    m=Oracle(words,fixture(c),c);m.cut=cut
    if camera_delta is not None:
        p=STACK+c.phase+camera_delta-0x19C;data=bytes(m.memory[CAMERA+i]for i in range(0x400));m.memory.update({p+i:v for i,v in enumerate(data)});put(m.memory,GLOBAL_CAMERA,p)
    if event_delta is not None:
        normal=m.hook
        def hook(target):
            if target==DISPATCH:put(m.memory,m.raw_arguments[-1][0]+event_delta,0xA0B0C0D0)
            normal(target)
        m.hook=hook
    m.initial=dict(m.memory);failure=None
    try:m.run()
    except (AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as error:failure=(type(error).__name__,str(error))
    return m,failure
def state(m,failure):return m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.events,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,failure
def main():
    dest=O/'literal-v16.json';assert not dest.exists();original,raw,fitted=roots();cuts=camera_aliases=event_aliases=unsafe=0;outcomes={}
    selected=(Case(active=0),Case(seed=2),Case(seed=3,fade=1),Case(seed=4,phase_value=2,scene_value=37),Case(seed=5,phase_value=255,scene_value=37,post_kind=1),Case(seed=7,mutation=7,scene_value=37,phase_value=1,post_kind=3,phase=8))
    for c in selected:
        full,error=execute(original,c);assert error is None
        for cut in range(full.all_accesses+1):
            a,af=execute(original,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<full.all_accesses:assert af is not None and af[0]=='AccessBoundary';cuts+=1
    for phase,delta in itertools.product((0,8),range(-96,40,4)):
        c=Case(seed=9,phase=phase,phase_value=1,scene_value=37);a,af=execute(original,c,camera_delta=delta);b,bf=execute(fitted,c,camera_delta=delta);assert state(a,af)==state(b,bf),(phase,delta,'camera');camera_aliases+=1
        key='return'if af is None else af[0];outcomes['camera_'+key]=outcomes.get('camera_'+key,0)+1
    for phase,delta in itertools.product((0,8),range(-64,36,4)):
        c=Case(seed=13,phase=phase,phase_value=1,scene_value=37);a,af=execute(original,c,event_delta=delta);b,bf=execute(fitted,c,event_delta=delta);assert state(a,af)==state(b,bf),(phase,delta,'event');event_aliases+=1
        key='return'if af is None else af[0];outcomes['event_'+key]=outcomes.get('event_'+key,0)+1
    for group,mode,scene,phase in itertools.product(range(2),(0,1,0xFFFFFFFF,0x80000000),(0,1,36,255),(0,8)):
        c=Case(seed=unsafe+19,group=group,mode=mode,phase_value=1,scene_value=scene,post_kind=2,phase=phase,unsafe=1);a,af=execute(original,c);b,bf=execute(fitted,c);assert af is None and state(a,af)==state(b,bf)
        assert read(a.memory,CURRENT_SCENE)==read(a.initial,STACK+phase-16),(c,'initial private saved-scene word');unsafe+=1
    row=dict(passed=True,selected_complete_runs=len(selected),fired_actual_access_cuts=cuts,original_and_fitted_full_literal_cut_states_equal=True,raw_access_prefix_parity_not_claimed=True,camera_fields_actually_overlap_private_frame=True,camera_aliases=camera_aliases,event_relative_private_writes=event_aliases,alias_outcomes=outcomes,undefined_saved_scene_literal_cases=unsafe,arbitrary_initial_private_word_preserved_literally=True,undefined_paths_excluded_from_native_and_portable_C=True,portable_C_private_alias_or_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
