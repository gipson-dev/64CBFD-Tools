import unittest
from tools.experiments import game_triple_transform_constructor_151669a0_owner as owner,game_triple_transform_constructor_151669a0_link as link,game_triple_transform_constructor_151669a0_image as image,game_triple_transform_constructor_151669a0_rebases as rebases,game_triple_transform_constructor_151669a0_normalization as normalization
from tools.tests import game_triple_transform_constructor_151669a0_guest as guest,game_triple_transform_constructor_151669a0_caller as caller,game_triple_transform_constructor_151669a0_native as native
class TripleTransformConstructorTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_and_all_callers(self):
  self.assertEqual(guest.main()['executions'],3696);self.assertEqual(caller.main()['executions'],144)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],1479)
 def test_04_actual_relocation_links(self):self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
