"""Direct C callback: mixed owner, actual recipe, full image and caller ABI."""
import unittest
from tools.experiments import game_secondary_angle_motion_150ea944_match as objects
from tools.experiments import game_secondary_angle_motion_150ea944_make as make
from tools.experiments import game_secondary_angle_motion_150ea944_image as image
from tools.experiments import game_secondary_angle_motion_150ea944_rebases as rebases
from tools.tests import game_secondary_angle_motion_150ea944_native as native
from tools.tests import game_secondary_angle_motion_150ea944_guest as guest
from tools.tests import game_secondary_angle_motion_150ea944_callers as callers
class SecondaryAngleMotionTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['new_guards'],q['raw_and_padded_neighbors'],q['mixed_owner_GLOBAL_ASM_bodies_retained']),(115,0,10,5));self.assertTrue(q['raw_payload_and_bindings_exact']);self.assertTrue(q['both_complete_padders_equal'])
  self.assertEqual(make.main()['commands'],5);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(326,0))
 def test_02_native_SDK32_binary32_and_integer_boundaries(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(1400,3,7));self.assertTrue(q['all160_bytes_checked'])
 def test_03_guest_reachable_words_aliases_fault_prefixes(self):
  q=guest.main();self.assertEqual((q['cases'],q['executions'],q['reachable_words'],q['normalized_access_fault_quadruples']),(1254,5016,111,146));self.assertEqual(q['unreachable_word_indices'],[27,48,67,112]);self.assertTrue(q['literal_full_state_equal'])
 def test_04_real_registration_and_return_discard_windows(self):
  q=callers.main();self.assertEqual((q['row'],q['connected_executions'],q['return_poisons']),(60,384,4));self.assertTrue(q['return_ignored_proven']);self.assertEqual(q['ABI'],'void(u8 *effect)');self.assertFalse(q['whole_parent_qualified'])
 def test_05_actual_GNU_relocations_and_strict_image_controls(self):
  q=rebases.main();self.assertEqual((q['GNU_links'],len(q['strict_image_rejected_controls'])),(16,8));self.assertTrue(q['all115_words_and_bindings_exact'])
if __name__=='__main__':unittest.main()
