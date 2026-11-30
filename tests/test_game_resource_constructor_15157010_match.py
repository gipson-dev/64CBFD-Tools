import unittest
from tools.experiments import game_resource_constructor_15157010_owner as owner,game_resource_constructor_15157010_link as link,game_resource_constructor_15157010_image as image,game_resource_constructor_15157010_rebases as rebases,game_resource_constructor_15157010_normalization as normalization
from tools.tests import game_resource_constructor_15157010_guest as guest,game_resource_constructor_15157010_caller as caller,game_resource_constructor_15157010_native as native,game_resource_constructor_15157010_guards as guards
class ResourceConstructorTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_callers_faults(self):
  self.assertEqual(guest.main()['executions'],8744);self.assertEqual(caller.main()['executions'],80)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],6177)
 def test_04_relocations_and_guards(self):
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(len(guards.main()['fail_closed_controls']),8)
if __name__=='__main__':unittest.main()
