from tools.tests.game_textured_quad_factory_150e1ab0_match_model import *
def main():
    dest=O/'guest-v18.json';assert not dest.exists()and json.loads((O/'selection-v16.json').read_bytes())['passed']and json.loads((O/'normalization-v12.json').read_bytes())['passed']
    original,raw,normal=original_words(),raw_words(),normal_words();assert normal==original;seen=set();count=0
    for c in corpus():
        pair=[Machine(w,c)for w in(original,raw,normal)]
        for m in pair:m.run();assert preserved(m),('Preserved',c)
        assert public_state(pair[0])==public_state(pair[1]),('Public',c)
        assert full_state(pair[0])==full_state(pair[2]),('Literal',c)
        seen.update((pc-ENTRY)//4 for pc in pair[0].visits if ENTRY<=pc<ENTRY+612);count+=1
    assert seen==set(range(153))-{116},sorted(set(range(153))-seen);cuts=0
    for c in(Case(),Case(4,1,2,4,8,3,0,255),Case(7,255,1,1,0,2,AUX,39),Case(4,1,1,0,8,1,AUX,-1,1)):
        good=Machine(original,c);good.run()
        for cut in range(good.all_accesses):
            pair=[Machine(w,c)for w in(original,normal)]
            for m in pair:
                m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Cut not fired',c,cut))
            assert full_state(pair[0])==full_state(pair[1]),('Access prefix',c,cut);cuts+=1
    bad=list(normal);assert bad[2]==0xafb00020;bad[2]=0xafb0001c;c=Case();a,b=Machine(original,c),Machine(bad,c);a.run()
    try:b.run()
    except AssertionError:pass
    assert public_state(a)==public_state(b)and not preserved(b)
    row=dict(passed=True,cases=count,executions=count*3,reached_original_words=len(seen),unreachable_original_words=[116],unreachable_word_preserved_literally=True,public_bytes=PUBLIC_BYTES,native_domain_wire_bytes=WIRE_BYTES,raw_complete_public_memory_call_transcripts_and_boundary_wires_equal=True,normalized_complete_CPU_RAM_private_stack_trace_equal=True,all_saved_GPR_FPR_and_SP_preserved=True,fired_complete_access_prefix_cuts=cuts,effective_publicly_invisible_saved_S0_control=1,all256_mode_bytes_and_signed_texture_indices_covered=True,all_three_allocation_outcomes_and_null_link_deletion_covered=True,dimensions_zero_one_and_65535_covered=True,all_retained_record_vertex_and_header_bytes_unmasked=True,signed_zero_subnormal_nearby_float_and_overflow_arithmetic_covered=True,guest_only_incoming28_argument_home_mutations=True,allocator_mandatory_header_byte1_and12_updates_emulated=True,deep_helpers_hardware_FCSR_or_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

def literal_aliases():
    dest=O/'literal-aliases-v23.json';assert not dest.exists();count=returned=faulted=0
    for offset,phase in itertools.product((0x10,0x20,0x24,0x28,0x2c,0x30,0x48,0x5c),(0,8)):
        c=Case(0,0,1,0,phase,0,AUX,0);address=STACK+phase-72+offset
        class Alias(Machine):
            def hook(self,target):
                super().hook(target)
                if target==ALLOC:
                    self.output=address;self.r[2]=address;self.memory[address+1]=0;self.memory[address+12]=255;self.after_wires[-1]=wire(self.memory)
        pair=[Alias(w,c)for w in(original_words(),normal_words())];states=[]
        for m in pair:
            try:m.run();states.append(('return',))
            except AssertionError as e:states.append(('literal model fault',str(e)))
        assert states[0]==states[1]and full_state(pair[0])==full_state(pair[1]),(offset,phase,states)
        returned+=states[0][0]=='return';faulted+=states[0][0]!='return';count+=1
    c=Case();a=Machine(original_words(),c);bad=list(normal_words());assert bad[35]==0xc7a20030;bad[35]=0xc7a2002c;b=Machine(bad,c)
    a.run();b.run();assert public(a.memory)==public(b.memory)and a.calls!=b.calls
    row=dict(passed=True,literal_heap_return_alias_diagnostics=count,returned_pairs=returned,matched_fault_or_saved_register_failures=faulted,normalized_original_complete_CPU_RAM_private_stack_and_trace_equal=True,raw_C_or_native_lifetime_claim=False,effective_public_memory_invisible_wrong_spill_reload_argument_control=1,public_memory_unchanged_but_helper_FP_lane_detects_defect=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main();literal_aliases()
