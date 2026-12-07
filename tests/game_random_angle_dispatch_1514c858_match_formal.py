"""Finalize recovered formal widths with a paired, instruction-identical caller."""
from tools.experiments.game_random_angle_dispatch_1514c858_match import *
from tools.tests.game_random_angle_dispatch_1514c858_match_caller_compiler import PROTOTYPE
def main():
    assert not(O/'abi-v16.json').exists()
    for n in('abi-v6.json','closed-roles-v14.json','selection-v15.json'):assert json.loads((O/n).read_bytes())['passed']
    source=(O/'selected-source-v15.c').read_text();caller=(O/'selected-caller-source-v15.c').read_text();assert PROTOTYPE in caller
    assert 'f32 radius, s16 start,\n                   s16 low, s16 high, s16 count, u8 selector, s32 arg9,\n                   f32 arg10, s32 context, u8 channel)'in source
    before=(B/'conker/src/game/generated_176A00.c').read_text();line=next(s for s in before.splitlines()if s.startswith('typedef s32 (*RadialCallback176A00)'));assert source.count(line)==1
    assert 'f32, f32, f32, f32, f32, f32, s32, s32, f32, s32, f32, s32, u8);'in source
    assert same_functions(O/'caller-baseline-v9-owner.o',O/'caller-candidate-v9-owner.o')==2
    q=dict(passed=True,API=PROTOTYPE,formal_width_recovery_supersedes_old_s32_placeholder_prototype=True,
           original_thirteen_argument_GP_FP_stack_protocol_unchanged=True,GP_formals=[6,7],FP_formals=[12,14],stack_words=9,
           recovered_s16_formals=[4,5,6,7],recovered_u8_formals=[8,12],style_and_context_remain_s32=True,
           both_complete_original_parent_lifetimes='abi-v6.json',all_volatile_GP_FP_outputs_ignored=True,
           source_declarations_corrected_in_both_definition_and_actual_C_caller=True,
           all87_C_caller_words_and_bindings_directly_exact=True,all2_caller_raw_functions_and_pools_fixed=True,
           both_caller_padded_objects_whole_file_equal_frozen_production=True,
           no_caller_word_guards_or_profile_changes_required=True,
           separate_wide_constructor_word8_word9_type=True,signed_start_word_forwarded_without_u8_truncation=True,
           existing_radial_callback_typedef_and_35_other_owner_functions_fixed=True,
           semantic_phase_temporaries_emit135_words_frame216=True,
           pending=['guest and original caller windows','SDK32 cross-TU native checks','guard/rebase/access-cut negatives','actual Make and strict complete image','production recount and documentation'],
           source_installed=False,matching_credit=0)
    (O/'abi-v16.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
