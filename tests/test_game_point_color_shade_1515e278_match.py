"""Fresh instruction, native, owner, recipe, rebase and whole-image gates."""
import unittest
from tools.experiments import game_point_color_shade_1515e278_block as block,game_point_color_shade_1515e278_owner as owner,game_point_color_shade_1515e278_actual as actual,game_point_color_shade_1515e278_rebases as rebases,game_point_color_shade_1515e278_image as image
from tools.tests import game_point_color_shade_1515e278_guest as guest,game_point_color_shade_1515e278_native as native
class PointColorShadeTests(unittest.TestCase):
 def test_01_instruction_proof_original_helpers_callers_and_SDK32(self):
  self.assertEqual(block.main()['checked_words'],18)
  self.assertEqual(guest.main()['executions'],1553)
  self.assertEqual(native.main()['executions'],13824)
 def test_02_both_complete_owners_five_stage_recipe_rebases_and_whole_image(self):
  self.assertEqual(owner.main()['checked_words'],18)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
