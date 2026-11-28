"""Direct overlap selection, pointer ABI, exact guest scope and two-owner image."""
import unittest
from tools.experiments import game_entity_overlap_collector_151873e4_match as objects
from tools.experiments import game_entity_overlap_collector_151873e4_make as make
from tools.experiments import game_entity_overlap_collector_151873e4_provider as provider
from tools.experiments import game_entity_overlap_collector_151873e4_image as image
from tools.experiments import game_entity_overlap_collector_151873e4_rebases as rebases
from tools.experiments import game_entity_overlap_collector_151873e4_packet as packet
from tools.tests import game_entity_overlap_collector_151873e4_native as native
from tools.tests import game_entity_overlap_collector_151873e4_guest as guest
from tools.tests import game_entity_overlap_collector_151873e4_callers as callers
class EntityOverlapTests(unittest.TestCase):
 def test_01_two_owners_actual_Make_and_independent_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['frame'],q['direct_bound_words'],q['new_guards'],q['raw_and_padded_neighbors']),(127,32,127,0,31));self.assertTrue(q['both_before_objects_equal_frozen']);self.assertTrue(q['both_complete_padders_equal'])
  q=provider.main();self.assertEqual((q['all_other_raw_functions_unchanged'],q['added_O32_argument_home_stores'],q['actual_Make_commands_per_phase']),(16,4,5));self.assertTrue(q['all_complete_padded_owner_bytes_equal_declared_ABI_reference']);self.assertEqual(q['matching_credit'],0);self.assertEqual((q['preexisting_handwritten_odd_FPR_warnings'],q['new_assembler_warnings']),(41,0))
  q=make.main();self.assertEqual(q['commands'],3);self.assertTrue(q['guard_history_unchanged']);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(packet.MANIFEST['image_changed_bytes'],0));self.assertEqual(q['declared_changed_functions'],['func_151873E4','func_150A5E44']);self.assertEqual(q['provider_matching_credit'],0)
 def test_02_native_typed_pointer_arguments_and_full_objects(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(2048,3,8));self.assertTrue(q['complete_public_bytes_and_pointer_identities_checked']);self.assertTrue(q['actual_related_owner_definition_LTO_compatible']);self.assertTrue(q['wrong_integer_matrix_prototype_rejected_by_LTO']);self.assertEqual(q['compiler_warnings'],0)
 def test_03_original_raw_and_padded_literal_states(self):
  q=guest.main();self.assertEqual((q['cases'],q['executions'],q['reachable_words'],q['access_fault_quadruples']),(896,3584,126,3652));self.assertEqual(q['unreachable_word_indices'],[13]);self.assertTrue(q['literal_complete_normal_states_equal']);self.assertTrue(q['literal_fault_prefix_states_equal']);self.assertFalse(q['native_private_or_invalid_typed_aliases_claimed'])
 def test_04_original_caller_window_and_context_wrapper(self):
  q=callers.main();self.assertEqual((q['original_window_words_executed'],q['connected_executions'],q['child_reachable_words_executed'],len(q['effective_controls'])),(45,3024,126,4));self.assertTrue(q['seven_original_argument_words_qualified']);self.assertTrue(q['caller_consumes_count_and_stores_result']);self.assertTrue(q['original_context_wrapper']['all_words_executed']);self.assertFalse(q['complete_original_parent_qualified'])
 def test_05_actual_GNU_rebases_and_rejected_image_mutations(self):
  q=rebases.main();self.assertEqual((q['GNU_links'],len(q['strict_image_rejected_controls'])),(16,13));self.assertTrue(q['all127_words_and29_bindings_exact']);self.assertEqual(q['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
