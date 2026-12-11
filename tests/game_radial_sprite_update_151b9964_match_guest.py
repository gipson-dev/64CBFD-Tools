"""Validate raw C behavior and complete normalized CPU/access-prefix identity."""
from tools.tests.game_radial_sprite_update_151b9964_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def full_state(m):
    return (m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,
            m.trace,m.current_pc,m.delay_of,m.all_accesses)

def main():
    dest=O/'guest-private-v78.json';assert not dest.exists()
    assert json.loads((O/'objects-v77.json').read_bytes())['passed']
    original=struct.unpack('>163I',(O/'original-target.bin').read_bytes())
    raw=words(72)
    normal=tuple(bound_blob(*payload(O/'selected-v77-generated.o',FN),SYMBOLS))
    assert normal==original
    seen=set();count=0
    for c in corpus():
        machines=[]
        for w in (original,raw,normal):
            m=Machine(w,c);m.run();verify(m,c);machines.append(m)
        assert full_state(machines[0])==full_state(machines[2]),c
        seen.update(machines[0].visits);count+=1
    missing=sorted((pc-ENTRY)//4 for pc in set(range(ENTRY,ENTRY+652,4))-seen)
    assert missing==[65],missing
    cuts=0
    cases=(Case(mode=1,mutation=63,phase=8),Case(mode=0,mutation=63),
           Case(mode=2,y=1,ground=0,velocity=-1),Case(mode=0,y=100,ground=-20,ticks=0xffffffff))
    for c in cases:
        good=Machine(original,c);good.run()
        for cut in range(good.all_accesses):
            pair=[]
            for w in (original,normal):
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('access cut did not fire',cut))
                pair.append(m)
            assert full_state(pair[0])==full_state(pair[1]),(c,cut)
            cuts+=1
    # The public result alone cannot detect every private home defect.
    c=Case(mode=1,mutation=0);good=Machine(original,c);good.run()
    bad=list(normal);assert bad[29]&0xffff==0x50;bad[29]=(bad[29]&0xffff0000)|0x54
    wrong=Machine(tuple(bad),c);wrong.run()
    assert public(wrong.memory)==public(good.memory)and wrong.calls==good.calls
    assert full_state(wrong)!=full_state(good)
    # A literal comparison also protects the statically unreachable duplicate.
    bad=list(normal);bad[65]^=1;unreachable=Machine(tuple(bad),c);unreachable.run()
    assert full_state(unreachable)==full_state(good)and tuple(bad)!=original
    row=dict(passed=True,cases=count,executions=count*3,raw_C_and_original_public_bytes_calls_observations_equal=True,
             normalized_complete_CPU_memory_registers_private_stack_and_trace_equal=True,
             reached_original_words=len(seen),unreachable_literal_pinned_words=missing,
             fired_complete_access_prefix_cuts=cuts,both_stack_phases=True,
             effective_publicly_invisible_private_home_control=1,effective_unreachable_literal_control=1,
             actual_registry_type_and_two_TU_native_receipts='native-v74.json',
             FCSR_hardware_and_deep_provider_execution_not_claimed=True,
             source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
