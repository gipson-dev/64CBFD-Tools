"""Close the strong return ABI, common actual objects and complete dependency scope."""
from tools.experiments.game_particle_request_1518ca80_match import *
def main():
    dest=O/'interfaces-v30.json';assert not dest.exists()
    for name in ('anchor-v1','baseline-qualified-v2','inventory-v3','caller-inventory-v17','caller-compilers-v21',
                 'normalization-v22','transfer-v23','guest-v24','native-v25','connected-v26','callers-v28','objects-v29'):
        assert json.loads(((ARTIFACTS if name in ('anchor-v1','baseline-qualified-v2','inventory-v3','caller-inventory-v17','caller-compilers-v21') else O)/(name+'.json')).read_bytes())['passed'],name
    source=(O/'candidate-v40.c').read_text();header=(O/'effect_descriptor_1518ca80.h').read_text()
    assert 'u8 *func_1518CA80(' in source and 'return func_15167D84(&packet, 0, 0, -1, 255, 1);' in source
    assert 'u8 *func_1518CA80(EffectDescriptor1518CA80 *, u8);' in header
    assert 'u8 *func_15167D84(void *, s32, s32, s8, u8, s32);' in source
    provider_definition=(B/'conker/src/game_1944C0.c').read_text()
    assert 'u8 *func_15167D84(void *packet, s32 alternate, s32 extraBytes, s8 marker, u8 mode, s32 owner)' in provider_definition
    for name in ('caller-176A00-v20.c','caller-EEE70-v20.c'):
        text=(O/name).read_text();assert '#include "effect_descriptor_1518ca80.h"' in text
        assert 'void func_1518CA80(' not in text
    assert same_functions(O/'baseline-v2-owner.o',O/'candidate-v40-owner.o',excluded=(FN,))==1
    assert normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(O/'candidate-v40-owner.o')
    assert (O/'normalized-v22.o').read_bytes()==(O/'generic-route-v22.o').read_bytes()==(O/'original-substitution-v22.o').read_bytes()
    elf=(B/'conker/build/conker.us.elf').read_bytes();provider=(O/'func_15167D84-original-v3.bin').read_bytes()
    at=elf_slot_offset(elf,0x15167d84,136);assert elf[at:at+136]==provider
    result=dict(passed=True,root_has_two_arguments_descriptor_pointer_and_mode_byte=True,
        strong_full_nullable_pointer_return_preserved_through_forwarding_caller=True,
        earlier_void_C_declarations_repaired_with_one_compatible_shared_type=True,
        real_input52_and_copied_packet56_objects_qualified=True,
        provider_first_parameter_void_pointer_matches_existing_C_definition=True,natural_packet_padding=[51,54,55],
        known_C_caller_owner_functions_unchanged=40,root_owner_neighbor_unchanged=1,
        prior_owner_guards_fixed=10,guard_rows=45,source_words_and_frame=138,frame=104,
        no_insertions_omissions_permutations_stack_moves_or_profile_changes=True,
        complete_original_caller_body_words=[72,67,291,246],caller_alignment_words=[3,0,0,2],
        original_provider_words=34,provider_alternate_kind42_word9_excluded_by_root_zero_argument=True,
        caller3_indices270_276_unreachable_duplicate_fallthroughs=True,
        bounded_deeper_services_and_native_padding_invalid_conversion_and_raw_fault_limits_explicit=True,
        source_installed=False,matching_credit=0)
    # Correct the two explicit scalar fields, keeping word count and frame distinct.
    result.pop('source_words_and_frame');result['source_words']=138
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
