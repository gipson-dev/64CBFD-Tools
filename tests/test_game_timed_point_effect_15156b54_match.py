import unittest
from tools.experiments import game_timed_point_effect_15156b54_block as block,game_timed_point_effect_15156b54_owner as owner,game_timed_point_effect_15156b54_actual as actual,game_timed_point_effect_15156b54_rebases as rebases,game_timed_point_effect_15156b54_image as image
from tools.tests import game_timed_point_effect_15156b54_guest as guest,game_timed_point_effect_15156b54_native as native
class TimedPointEffectTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],36)
  self.assertEqual(guest.main()['executions'],3088)
  self.assertEqual(native.main()['executions'],4632)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],36)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
