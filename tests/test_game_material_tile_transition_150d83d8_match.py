"""Material transition: register proof, actual C/ABI, exact linked image."""
import unittest
from tools.experiments import game_material_tile_transition_150d83d8_match as objects
from tools.experiments import game_material_tile_transition_150d83d8_make as make
from tools.experiments import game_material_tile_transition_150d83d8_image as image
from tools.experiments import game_material_tile_transition_150d83d8_boundaries as boundaries
from tools.tests import game_material_tile_transition_150d83d8_behavior as behavior
from tools.tests import game_material_tile_transition_150d83d8_callers as callers
from tools.tests import game_material_tile_transition_150d83d8_symbolic as symbolic
class MaterialTransitionTests(unittest.TestCase):
 def test_01_register_proof_owner_actual_Make_and_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['text_word_guards'],q['raw_and_padded_neighbors']),(110,16,8));self.assertTrue(q['both_complete_padders_equal'])
  q=symbolic.main();self.assertEqual((q['inductive_paths'],q['negative_controls']),(16,20));self.assertTrue(q['exact_public_access_order'])
  self.assertEqual(make.main()['commands'],3);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(358,0))
 def test_02_actual_SDK_native32_wrapping_ticks_and_boundaries(self):
  q=behavior.native();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(1732,3,8));self.assertTrue(q['strict_aliasing_trapping_UBSan_LTO_types'])
 def test_03_guest_all_words_order_and_fault_prefixes(self):
  q=behavior.guest();self.assertEqual((q['cases'],q['runs'],q['all_words_executed'],q['normalized_fault_quadruples']),(570,2280,110,342));self.assertTrue(q['raw_access_order_equal'])
 def test_04_actual_dispatch_and_result_window(self):
  q=callers.main();self.assertEqual((q['connected_runs'],q['actual_table_index'],q['child_words_executed']),(488,19,110));self.assertTrue(q['effective_nonzero_result_control']);self.assertFalse(q['full_parent_qualified'])
 def test_05_effective_guards_and_independent_GNU_rebases(self):
  q=boundaries.main();self.assertEqual((q['removals_visible'],q['stale_expected_words_rejected'],q['GNU_links']),(32,32,16));self.assertTrue(q['raw_inductive_proof_at_each_rebase'])
if __name__=='__main__':unittest.main()
