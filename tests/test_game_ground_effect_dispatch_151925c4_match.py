import unittest
from tools.experiments import game_ground_effect_dispatch_151925c4_owner as owner,game_ground_effect_dispatch_151925c4_link as link,game_ground_effect_dispatch_151925c4_image as image,game_ground_effect_dispatch_151925c4_rebases as rebases,game_ground_effect_dispatch_151925c4_normalization as normalization,game_ground_effect_dispatch_151925c4_caller_build as caller_build
from tools.tests import game_ground_effect_dispatch_151925c4_guest as guest,game_ground_effect_dispatch_151925c4_caller as caller,game_ground_effect_dispatch_151925c4_native as native
class GroundEffectDispatchTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();caller_build.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_and_all_callers(self):
  self.assertEqual(guest.main()['executions'],32768);self.assertEqual(caller.main()['executions'],32768)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],221184)
 def test_04_actual_relocation_links(self):self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
