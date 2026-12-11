from tools.tests.game_scaled_point_endpoints_151b9408_match_model import *
def main():
    dest=O/'guest-v24.json';assert not dest.exists()
    assert json.loads((O/'selection-v17.json').read_bytes())['passed']and json.loads((O/'normalization-v11.json').read_bytes())['passed']
    original=original_words();raw=words();normal=tuple(bound_blob((O/'derived-v11.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v11-relocations.json').read_bytes()).items()},SYMBOLS));assert normal==original
    count=0;seen=set()
    for c in corpus():
        machines=[]
        for body in(original,raw,normal):
            m=Machine(body,c);m.run();assert preserved(m)and m.r[2]==1;machines.append(m)
        assert public_state(machines[0])==public_state(machines[1]),c
        assert full_state(machines[0])==full_state(machines[2]),c
        seen.update(machines[0].visits);count+=1
    assert len(seen)==150,len(seen)
    cuts=0
    for c in(Case(),Case(1,63,8,9),Case(6,16,0,8)):
        good=Machine(original,c);good.run()
        for cut in range(good.all_accesses):
            pair=[]
            for body in(original,normal):
                m=Machine(body,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('access cut did not fire',cut))
                pair.append(m)
            assert full_state(pair[0])==full_state(pair[1]),(c,cut);cuts+=1
    c=Case(1);good=reference(c);bad=list(original);assert bad[1]==0xafb00028;bad[1]=0xafb00030
    wrong=Machine(tuple(bad),c)
    try:wrong.run()
    except AssertionError as error:assert error.args==(('saved register',16),),error.args
    else:raise AssertionError('Saved-register control did not fire')
    assert public_state(wrong)==public_state(good)and not preserved(wrong)and full_state(wrong)!=full_state(good)
    row=dict(passed=True,cases=count,executions=count*3,reached_original_words=len(seen),raw_public_bytes_return_calls_observations_and_provider_effects_equal=True,all_saved_GPR_FPR_and_SP_preserved=True,normalized_full_CPU_memory_private_stack_and_trace_equal=True,fired_complete_access_prefix_cuts=cuts,effective_publicly_invisible_saved_S0_control=1,both_stack_phases=True,all_public_objects_pairwise_disjoint_and_outside_stack=True,opaque_rotation_and_point_provider_mutations=True,native_actual_parent_connected_point_and_full_image_gates_pending=True,FCSR_hardware_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
