"""Type defaults: complete owner, ABI, normal/raw and precise normalized faults."""
import unittest
from tools.experiments import game_type_parameter_defaults_151216f8_match as objects
from tools.experiments import game_type_parameter_defaults_151216f8_make as make
from tools.experiments import game_type_parameter_defaults_151216f8_image as image
from tools.experiments import game_type_parameter_defaults_151216f8_rebases as rebases
from tools.experiments import game_type_parameter_defaults_151216f8_guards as guards
from tools.tests import game_type_parameter_defaults_151216f8_native as native
from tools.tests import game_type_parameter_defaults_151216f8_guest as guest
from tools.tests import game_type_parameter_defaults_151216f8_callers as callers
class TypeParameterDefaultsTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['new_guards'],q['raw_and_padded_neighbors'],q['mixed_owner_GLOBAL_ASM_bodies_retained']),(115,2,4,1));self.assertTrue(q['normalized_payload_and_bindings_exact']);self.assertTrue(q['both_complete_padders_equal'])
  self.assertEqual(make.main()['commands'],5);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(394,0))
 def test_02_native_SDK32_all_type_bytes_and_flags(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(9216,3,6));self.assertTrue(q['all2464_bytes_checked'])
 def test_03_guest_reachable_words_aliases_and_normalized_faults(self):
  q=guest.main();self.assertEqual((q['cases'],q['executions'],q['reachable_words'],q['normalized_access_fault_triples']),(2508,10032,114,66));self.assertEqual(q['unreachable_word_indices'],[106]);self.assertTrue(q['literal_normal_completion_state_equal']);self.assertTrue(q['raw_flag_load_fault_F18_difference_observed']);self.assertFalse(q['raw_fault_full_state_parity_claimed'])
 def test_04_both_original_direct_call_windows(self):
  q=callers.main();self.assertEqual((q['actual_window_words_executed'],q['connected_executions'],q['return_poisons']),(31,2304,4));self.assertTrue(q['child_V0_unused_before_next_call']);self.assertTrue(q['effective_V0_read_control']);self.assertEqual(q['ABI'],'void(u8 *actor)');self.assertFalse(q['complete_parents_qualified'])
 def test_05_guard_rejections_GNU_links_and_image_controls(self):
  q=guards.main();self.assertEqual((len(q['guard_removals_visible']),len(q['stale_expected_words_rejected'])),(4,4))
  q=rebases.main();self.assertEqual((q['GNU_links'],len(q['strict_image_rejected_controls'])),(16,8));self.assertTrue(q['normalized115_words_and_bindings_exact'])
if __name__=='__main__':unittest.main()
