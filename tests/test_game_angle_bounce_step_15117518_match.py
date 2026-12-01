"""Fresh source, symbolic spill, guest/native, owner, link and full-image gates."""
import unittest
from tools.experiments import game_angle_bounce_step_15117518_block as block,game_angle_bounce_step_15117518_owner as owner,game_angle_bounce_step_15117518_actual as actual,game_angle_bounce_step_15117518_rebases as rebases,game_angle_bounce_step_15117518_image as image
from tools.tests import game_angle_bounce_step_15117518_guest as guest,game_angle_bounce_step_15117518_native as native
class AngleBounceStepTests(unittest.TestCase):
 def test_01_all_path_roles_original_helpers_callers_and_SDK32(self):
  self.assertEqual(block.main()['overapproximated_return_paths'],545)
  self.assertEqual(guest.main()['executions'],9762)
  self.assertEqual(native.main()['executions'],9138)
 def test_02_both_owners_inserted_landings_recipe_rebases_and_image(self):
  self.assertEqual(owner.main()['checked_guard_rows'],73)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
