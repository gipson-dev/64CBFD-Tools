"""Fresh instruction, native, owner, recipe, rebase and whole-image gates."""
import unittest
from tools.experiments import game_angle_spring_step_151172d8_block as block,game_angle_spring_step_151172d8_owner as owner,game_angle_spring_step_151172d8_actual as actual,game_angle_spring_step_151172d8_rebases as rebases,game_angle_spring_step_151172d8_image as image
from tools.tests import game_angle_spring_step_151172d8_guest as guest,game_angle_spring_step_151172d8_native as native
class AngleSpringStepTests(unittest.TestCase):
 def test_01_instruction_proof_original_helpers_callers_and_SDK32(self):
  self.assertEqual(block.main()['checked_words'],36)
  self.assertEqual(guest.main()['direct_executions'],9024)
  self.assertEqual(native.main()['executions'],8592)
 def test_02_both_complete_owners_five_stage_recipe_rebases_and_whole_image(self):
  self.assertEqual(owner.main()['checked_words'],36)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
