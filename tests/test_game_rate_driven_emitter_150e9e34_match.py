"""Rate-driven emitter: exact C, checked literal, ABI, behavior and full image."""
import unittest
from tools.experiments import game_rate_driven_emitter_150e9e34_match as objects
from tools.experiments import game_rate_driven_emitter_150e9e34_make as make
from tools.experiments import game_rate_driven_emitter_150e9e34_image as image
from tools.experiments import game_rate_driven_emitter_150e9e34_boundaries as boundaries
from tools.tests import game_rate_driven_emitter_150e9e34_behavior as behavior

class RateDrivenEmitterTests(unittest.TestCase):
 def test_01_complete_owner_literal_padders_actual_Make_and_independent_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['slot_words'],q['frame'],q['text_word_guards']),(105,107,144,0))
  self.assertTrue(q['all105_instruction_words_direct_from_C']);self.assertTrue(q['both_complete_padders_equal'])
  self.assertEqual((q['provider_ABI_only_stub_words_before'],q['provider_ABI_only_stub_words_after'],q['provider_matching_credit']),(3,7,0))
  self.assertEqual(make.main()['commands'],5)
  q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(347,0))
  self.assertEqual(q['declared_changed_functions'],['func_150E9890','func_150E9E34'])
 def test_02_actual_SDK_native32_callback_and_RNG_contract(self):
  q=behavior.native();self.assertEqual(q['cases_per_profile'],1123);self.assertEqual(len(q['profiles']),3)
  self.assertEqual(len(q['effective_controls']),7);self.assertTrue(q['real_SDK32_first_member_callback'])
  self.assertTrue(q['strict_aliasing_UBSan_LTO_types'])
 def test_03_complete_guest_streams_seed_order_and_access_faults(self):
  q=behavior.guest();self.assertEqual((q['cases'],q['streams'],q['executed_body_words'],q['unreachable_break_word'],q['all_access_fault_quadruples']),(1123,4,104,70,125))
  self.assertTrue(q['full_terminal_machine_state_equal']);self.assertTrue(q['RNG_seed_only_side_effects'])
 def test_04_original_callback_dispatcher_and_three_return_poisons(self):
  q=behavior.callers();self.assertEqual((q['connected_runs'],q['original_parent_words'],q['parent_executed_words'],q['original_callback_table_entries'],q['index']),(576,45,45,104,41))
  self.assertTrue(q['typed_void_callback']);self.assertTrue(q['all_signed_sentinel_timer_release_paths'])
 def test_05_literal_code_ABI_binding_corruptions_and_independent_links(self):
  q=boundaries.main();self.assertEqual((q['pool_bit_controls'],q['target_and_provider_word_controls'],q['total_rejected_controls'],q['GNU_links']),(128,112,268,20))
  self.assertTrue(q['actual_GNU_Make_rejects_at_checker_before_assembly']);self.assertTrue(q['compiled_literal_mutation_preserves_all_target_words_and_bindings'])
if __name__=='__main__':unittest.main()
