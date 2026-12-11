from tools.tests.game_phase_effect_pair_15108850_match_model import *
def main():
    dest=O/'guest-v13.json';assert not dest.exists()and json.loads((O/'normalization-v10.json').read_bytes())['passed']
    original,raw,normal=original_words(),raw_words(),normal_words();assert normal==original
    seen=set();count=0
    for c in corpus():
        machines=[]
        for body in(original,raw,normal):
            m=Machine(body,c);m.run();assert preserved(m),('Saved state',c);machines.append(m)
        assert public_state(machines[0])==public_state(machines[1]),('Public state',c)
        assert full_state(machines[0])==full_state(machines[2]),('Normalized full state',c)
        seen.update(machines[0].visits);count+=1
    assert len(seen)==153,len(seen)
    cuts=0
    for c in(Case(),Case(3,7,7,8),Case(1,0,0,8),Case(1,3,8,0)):
        good=Machine(original,c);good.run()
        for cut in range(good.all_accesses):
            pair=[]
            for body in(original,normal):
                m=Machine(body,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Access cut did not fire',c,cut))
                pair.append(m)
            assert full_state(pair[0])==full_state(pair[1]),('Cut mismatch',c,cut);cuts+=1
    # A wrong F20/F21 save home leaves outputs/calls unchanged but loses saved state.
    bad=list(normal);assert bad[1]==0xf7b40018;bad[1]=0xf7b40010
    c=Case(1,7,0,0);a=Machine(original,c);b=Machine(tuple(bad),c);a.run()
    try:b.run()
    except AssertionError:
        assert public_state(a)==public_state(b)and not preserved(b)
    else:raise AssertionError('Saved-FPR defect escaped the shared fail-closed assertion')
    row=dict(passed=True,cases=count,executions=count*3,reached_original_words=len(seen),wire_bytes=WIRE_BYTES,raw_all_public_bytes_helper_arguments_and_retained_packets_equal=True,normalized_full_CPU_memory_private_stack_and_trace_equal=True,all_saved_GPR_FPR_and_SP_preserved=True,fired_complete_access_prefix_cuts=cuts,effective_publicly_invisible_saved_FP_state_control=1,provider_allocation_failures_descriptor_mutations_linked_owner_prefix_mutations_and_output_aliases_covered=True,guest_only_incoming_word_home_aliases_covered=True,all_public_regions_pairwise_disjoint_and_outside_private_stack=True,deep_factory_memcpy_hardware_FCSR_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
