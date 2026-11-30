import unittest
from tools.experiments import game_scene_start_151e30c4_owner as owner,game_scene_start_151e30c4_link as link,game_scene_start_151e30c4_image as image,game_scene_start_151e30c4_rebases as rebases,game_scene_start_151e30c4_normalization as normalization
from tools.tests import game_scene_start_151e30c4_guest as guest,game_scene_start_151e30c4_caller as caller,game_scene_start_151e30c4_native as native
class SceneStartTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_and_all_callers(self):
  self.assertEqual(guest.main()['executions'],2288);self.assertEqual(caller.main()['executions'],2048)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],1590)
 def test_04_actual_relocation_links(self):self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
