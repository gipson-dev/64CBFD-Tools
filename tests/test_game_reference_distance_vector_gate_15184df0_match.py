"""Direct FP gate: original frame/operands, native aliases and precise guest scope."""
import unittest
from tools.experiments import game_reference_distance_vector_gate_15184df0_match as objects
from tools.experiments import game_reference_distance_vector_gate_15184df0_make as make
from tools.experiments import game_reference_distance_vector_gate_15184df0_image as image
from tools.experiments import game_reference_distance_vector_gate_15184df0_rebases as rebases
from tools.tests import game_reference_distance_vector_gate_15184df0_native as native
from tools.tests import game_reference_distance_vector_gate_15184df0_guest as guest
from tools.tests import game_reference_distance_vector_gate_15184df0_callers as callers
class ReferenceDistanceVectorGateTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_and_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['frame'],q['new_guards'],q['raw_and_padded_neighbors']),(109,40,0,31));self.assertTrue(q['both_before_objects_equal_frozen']);self.assertTrue(q['both_complete_padders_equal']);self.assertTrue(q['compiler_pools_unchanged'])
  q=make.main();self.assertEqual(q['commands'],3);self.assertTrue(q['Makefile_unchanged']);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(326,0))
 def test_02_native_SDK32_ordered_float_aliases(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(9086,3,6));self.assertTrue(q['complete_public_bytes_checked']);self.assertTrue(q['finite_defined_conversion_domain']);self.assertFalse(q['FP_hardware_exception_flags_claimed'])
 def test_03_guest_reachable_words_and_literal_prefixes(self):
  q=guest.main();self.assertEqual((q['cases'],q['executions'],q['reachable_words'],q['access_fault_quadruples']),(9294,37176,108,3260));self.assertEqual(q['unreachable_word_indices'],[104]);self.assertTrue(q['literal_complete_normal_states_equal']);self.assertTrue(q['literal_fault_prefix_states_equal']);self.assertFalse(q['native_invalid_conversion_claimed'])
 def test_04_original_five_word_caller_and_branch(self):
  q=callers.main();self.assertEqual((q['original_window_words_executed'],q['connected_executions'],q['child_reachable_words_executed'],len(q['effective_pointer_and_return_controls'])),(11,7672,108,2));self.assertTrue(q['five_original_argument_words_qualified']);self.assertTrue(q['caller_consumes_Boolean_return']);self.assertFalse(q['complete_original_parent_qualified'])
 def test_05_actual_GNU_rebases_and_image_rejections(self):
  q=rebases.main();self.assertEqual((q['GNU_links'],len(q['strict_image_rejected_controls'])),(16,11));self.assertTrue(q['all109_words_and16_bindings_exact']);self.assertEqual(q['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
