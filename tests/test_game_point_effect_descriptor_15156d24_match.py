import unittest
from tools.experiments import game_point_effect_descriptor_15156d24_block as block,game_point_effect_descriptor_15156d24_owner as owner,game_point_effect_descriptor_15156d24_actual as actual,game_point_effect_descriptor_15156d24_rebases as rebases,game_point_effect_descriptor_15156d24_image as image
from tools.tests import game_point_effect_descriptor_15156d24_guest as guest,game_point_effect_descriptor_15156d24_native as native
class PointEffectDescriptorTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],16)
  self.assertEqual(guest.main()['executions'],1912)
  self.assertEqual(native.main()['executions'],2799)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],16)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
