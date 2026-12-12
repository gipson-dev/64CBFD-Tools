from tools.tests.game_linked_trail_sprite_151bc104_match_model import *
def main():
    dest=O/'guest-v35.json';assert not dest.exists()and json.loads((O/'normalization-v33.json').read_bytes())['passed']
    original,raw,normal=original_words(),raw_words(),normal_words();assert normal==original;seen=set();count=0
    for c in corpus():
        pair=[Machine(w,c)for w in(original,raw,normal)]
        for m in pair:m.run();assert preserved(m),('Preserved state',c)
        assert public_state(pair[0])==public_state(pair[1]),('Public state',c)
        assert full_state(pair[0])==full_state(pair[2]),('Literal state',c)
        seen.update(pair[0].visits);count+=1
    assert len(seen)==155,len(seen);cuts=0
    for c in(Case(),Case(4,7,7,8,3),Case(3,0,0,8,1),Case(0,7,16,0,2)):
        good=Machine(original,c);good.run()
        for cut in range(good.all_accesses):
            pair=[Machine(w,c)for w in(original,normal)]
            for m in pair:
                m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Cut did not fire',c,cut))
            assert full_state(pair[0])==full_state(pair[1]),('Fault prefix',c,cut);cuts+=1
    bad=list(normal);assert bad[1]==0xafb00048;bad[1]=0xafb00040;c=Case();a=Machine(original,c);b=Machine(bad,c);a.run()
    try:b.run()
    except AssertionError:pass
    assert public_state(a)==public_state(b)and not preserved(b)
    row=dict(passed=True,cases=count,executions=count*3,reached_original_words=len(seen),wire_bytes=WIRE_BYTES,raw_all_public_bytes_calls_packets_and_observations_equal=True,normalized_full_CPU_memory_private_stack_and_trace_equal=True,all_saved_GPR_FPR_and_SP_preserved=True,fired_complete_access_prefix_cuts=cuts,effective_publicly_invisible_saved_S0_control=1,signed_count_mode_gates_and_low_priority_byte_covered=True,all_three_allocation_success_failures_and_output_payload_aliases_covered=True,request_owner_global_and_header_mutations_covered=True,all_retained_packet_bytes_unmasked=True,guest_only_priority_context_incoming_home_mutations_covered=True,first_factory_mandatory_request_flag_update_emulated=True,deep_factories_memcpy_hardware_FCSR_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

def literal_aliases():
    dest=O/'literal-aliases-v45.json';assert not dest.exists()and json.loads((O/'guest-v35.json').read_bytes())['passed']
    original,normal=original_words(),normal_words();cases=0;frames=[]
    for offset,phase in itertools.product((0x20,0x34,0x50,0x54,0x58,0x5c,0x60,0x74,0x98,0xc0),(0,8)):
        c=Case(0,7,0,phase,0);owner=STACK+phase-224+offset;pair=[Machine(w,c,arguments=(owner,255,1))for w in(original,normal)]
        for m in pair:m.run();assert preserved(m)
        assert full_state(pair[0])==full_state(pair[1]),(offset,phase);cases+=1
        frames.append(dict(owner_offset=offset,phase=phase,owner=owner))
    c=Case();good=Machine(normal,c);bad=list(normal);assert bad[139]==0x8fa5005c;bad[139]=0x8fa50058;wrong=Machine(bad,c);good.run();wrong.run()
    assert wire(good.memory)==wire(wrong.memory)and good.calls!=wrong.calls
    row=dict(passed=True,literal_private_frame_owner_alias_cases=cases,frames=frames,original_and_normalized_complete_CPU_RAM_stack_and_trace_equal=True,raw_C_and_native_invalid_lifetime_aliases_not_claimed=True,effective_publicly_invisible_wrong_pointer_spill_reload_control=1,helper_argument_transcript_detects_defect_even_when_public_memory_equal=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='frames'}),flush=True)

if __name__=='__main__':main();literal_aliases()
