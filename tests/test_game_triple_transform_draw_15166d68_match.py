import unittest
from tools.experiments import game_triple_transform_draw_15166d68_owner as owner,game_triple_transform_draw_15166d68_link as link,game_triple_transform_draw_15166d68_image as image,game_triple_transform_draw_15166d68_rebases as rebases,game_triple_transform_draw_15166d68_normalization as normalization
from tools.tests import game_triple_transform_draw_15166d68_guest as guest,game_triple_transform_draw_15166d68_caller as caller,game_triple_transform_draw_15166d68_native as native
class TripleTransformDrawTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_and_all_callers(self):
  self.assertEqual(guest.main()['executions'],7568);self.assertEqual(caller.main()['executions'],720)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],5376)
 def test_04_actual_relocation_links(self):self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
