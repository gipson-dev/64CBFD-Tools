import unittest
from tools.experiments import game_damped_motion_15158684_block as block,game_damped_motion_15158684_owner as owner,game_damped_motion_15158684_actual as actual,game_damped_motion_15158684_rebases as rebases,game_damped_motion_15158684_image as image
from tools.tests import game_damped_motion_15158684_guest as guest,game_damped_motion_15158684_native as native
class DampedMotionTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],62)
  g=guest.main();self.assertEqual(g['executions'],1024);self.assertEqual(g['original_dispatch_cases'],64)
  n=native.main();self.assertEqual(n['selected_executions'],1536);self.assertEqual(n['native_original_C_dispatcher_executions'],1536)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],62)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
