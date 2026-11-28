"""Ring/proximity callback: inductive transfer, actual C/ABI and exact image."""
import unittest
from tools.experiments import game_actor_ring_proximity_151987cc_match as objects
from tools.experiments import game_actor_ring_proximity_151987cc_make as make
from tools.experiments import game_actor_ring_proximity_151987cc_image as image
from tools.experiments import game_actor_ring_proximity_151987cc_boundaries as boundaries
from tools.tests import game_actor_ring_proximity_151987cc_behavior as behavior
from tools.tests import game_actor_ring_proximity_151987cc_callers as callers
from tools.tests import game_actor_ring_proximity_151987cc_proof_controls as controls
from tools.tests import game_actor_ring_proximity_151987cc_guard_boundaries as guards

class ActorRingProximityTests(unittest.TestCase):
 def test_01_inductive_frame_roles_complete_owner_actual_Make_and_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['raw_frame'],q['retail_frame'],q['text_word_guards'],q['raw_and_padded_neighbors']),(108,80,96,58,68))
  self.assertTrue(q['both_complete_padders_equal']);self.assertEqual(sum(q['inductive_paths'].values()),33)
  q=controls.main();self.assertEqual(len(q['positive_register_controls']),2);self.assertEqual(len(q['effective_semantic_controls']),10)
  self.assertEqual(make.main()['commands'],5);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(331,0))
 def test_02_actual_SDK_native32_boundaries_signed_offset_and_all_objects(self):
  q=behavior.native();self.assertEqual(q['cases_per_profile'],4128);self.assertEqual(len(q['profiles']),3);self.assertEqual(len(q['effective_controls']),6)
  self.assertTrue(q['strict_aliasing_trapping_UBSan_LTO_types']);self.assertTrue(q['all_public_objects_and_unwritten_owner_bytes_checked'])
 def test_03_guest_all_words_public_alias_model_and_normalized_faults(self):
  q=behavior.guest();self.assertEqual((q['cases'],q['streams'],q['normalized_access_fault_triples']),(468,4,159))
  self.assertTrue(q['all108_words_executed']);self.assertTrue(q['raw_public_memory_and_quiet_epoch_reads_equal']);self.assertTrue(q['normalized_complete_terminal_states_equal'])
 def test_04_complete_original_ring_updater_and_real_callback_table(self):
  q=callers.main();self.assertEqual((q['connected_runs'],q['original_parent_words_pinned'],q['parent_words_executed'],q['child_words_executed'],q['actual_table_index']),(384,257,124,102,2))
  self.assertTrue(q['signed_selector_minus_one_skip']);self.assertTrue(q['effective_zero_child_return_control'])
 def test_05_pool_all_new_guards_corruption_and_independent_GNU_links(self):
  q=boundaries.main();self.assertEqual((q['total_rejected_controls'],q['GNU_links']),(326,20));self.assertTrue(q['raw_inductive_proof_repeated_at_all_rebases'])
  q=guards.main();self.assertEqual((q['new_guards'],q['removals_visible'],q['wrong_expected_words_rejected']),(58,116,116));self.assertTrue(q['actual_GNU_Make_rejects_at_checker_before_assembly'])
if __name__=='__main__':unittest.main()
