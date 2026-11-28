"""Bounded return ABI, closed spill pairs and exact actor extent instructions."""
import unittest
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_match as objects
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_make as make
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_image as image
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_rebases as rebases
from tools.tests import game_actor_matrix_extents_15184150_sequenced_native as native
from tools.tests import game_actor_matrix_extents_15184150_sequenced_guest as guest
from tools.tests import game_actor_matrix_extents_15184150_sequenced_callers as callers
class ActorMatrixExtentsTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_and_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['frame'],q['direct_bound_words'],q['new_guards'],q['raw_and_padded_neighbors']),(134,64,132,2,31));self.assertTrue(q['both_before_objects_equal_frozen']);self.assertTrue(q['both_complete_padders_equal']);self.assertTrue(q['compiler_pools_unchanged'])
  q=make.main();self.assertEqual((q['commands'],q['new_guard_rows']),(3,2));self.assertTrue(q['Makefile_unchanged']);self.assertTrue(q['existing_guard_history_preserved']);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(0,0))
 def test_02_native_typed_aliases_and_unused_partial_return(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(6352,3,6));self.assertTrue(q['complete_public_objects_and_pointer_identities_checked']);self.assertTrue(q['return_value_always_discarded']);self.assertTrue(q['warning_demotion_target_translation_unit_only']);self.assertTrue(q['provider_and_harness_strict_Werror']);self.assertEqual(len(q['warning_records']),9);self.assertTrue(all(not r['suppressed']for r in q['warning_records']))
 def test_03_normalized_literal_states_and_bounded_raw_public(self):
  q=guest.main();self.assertEqual((q['cases'],q['normalized_executions'],q['reachable_words'],q['normalized_access_fault_quadruples'],q['raw_public_equivalence_cases']),(7556,30224,133,2136,6660));self.assertEqual(q['unreachable_word_indices'],[30]);self.assertTrue(q['literal_normalized_complete_normal_states_equal']);self.assertTrue(q['literal_normalized_fault_prefix_states_equal']);self.assertFalse(q['raw_private_fault_order_claimed']);self.assertFalse(q['raw_literal_private_stack_state_claimed'])
 def test_04_complete_original_caller_and_ignored_child_return(self):
  q=callers.main();self.assertEqual((q['original_parent_words_pinned'],q['original_parent_reachable_words_executed'],q['child_reachable_words_executed']),(109,108,133));self.assertTrue(q['complete_original_parent_qualified']);self.assertTrue(q['four_original_argument_words_qualified']);self.assertTrue(q['child_return_ignored']);self.assertEqual(len(q['child_return_poison_values_ignored']),3);self.assertEqual(len(q['effective_controls']),2)
 def test_05_actual_GNU_rebases_and_guard_rejections(self):
  q=rebases.main();self.assertEqual((q['GNU_links'],len(q['strict_image_rejected_controls']),len(q['expected_word_guard_controls_rejected'])),(16,12,4));self.assertTrue(q['all134_words_and7_bindings_exact']);self.assertTrue(q['all_other_private_offsets_unchanged']);self.assertEqual(q['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
