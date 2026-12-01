"""Fresh scheduling, guest/native, original callers, owner, recipe and image gates."""
import unittest
from tools.experiments import game_path_effect_samples_1519cdb0_block as block,game_path_effect_samples_1519cdb0_owner as owner,game_path_effect_samples_1519cdb0_actual as actual,game_path_effect_samples_1519cdb0_rebases as rebases,game_path_effect_samples_1519cdb0_image as image
from tools.tests import game_path_effect_samples_1519cdb0_guest as guest,game_path_effect_samples_1519cdb0_callers as callers,game_path_effect_samples_1519cdb0_native as native
class PathEffectSampleTests(unittest.TestCase):
 def test_01_semantics_original_callers_and_SDK32(self):
  self.assertEqual(block.main()['changed_scheduling_words'],3)
  self.assertEqual(guest.main()['executions'],3088)
  self.assertEqual(callers.main()['executions'],1536)
  self.assertEqual(native.main()['executions'],4632)
 def test_02_owner_literal_binding_recipe_rebases_and_image(self):
  self.assertEqual(owner.main()['guard_rows'],3)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
