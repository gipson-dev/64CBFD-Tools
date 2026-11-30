import unittest
from tools.experiments import game_surface_effect_spawn_151cf898_owner as owner,game_surface_effect_spawn_151cf898_link as link,game_surface_effect_spawn_151cf898_image as image,game_surface_effect_spawn_151cf898_rebases as rebases,game_surface_effect_spawn_151cf898_normalization as normalization,game_surface_effect_spawn_151cf898_caller_build as caller_build
from tools.tests import game_surface_effect_spawn_151cf898_guest as guest,game_surface_effect_spawn_151cf898_caller as caller,game_surface_effect_spawn_151cf898_native as native
class SurfaceEffectSpawnTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();caller_build.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_and_all_callers(self):
  self.assertEqual(guest.main()['executions'],35160);self.assertEqual(caller.main()['executions'],17696)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],12945)
 def test_04_actual_relocation_links(self):self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
