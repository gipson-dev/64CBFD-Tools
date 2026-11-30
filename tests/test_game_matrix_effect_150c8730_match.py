import unittest
from tools.experiments import game_matrix_effect_150c8730_packet as p,game_matrix_effect_150c8730_owner as owner,game_matrix_effect_150c8730_link as link,game_matrix_effect_150c8730_image as image,game_matrix_effect_150c8730_rebases as rebases
from tools.tests import game_matrix_effect_150c8730_guest as guest,game_matrix_effect_150c8730_caller as caller,game_matrix_effect_150c8730_native as native,game_matrix_effect_150c8730_guards as guards
class AttachmentEffectTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_callback_and_faults(self):
  self.assertEqual(guest.main()['cases_per_stream'],624);self.assertEqual(caller.main()['executions'],48)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],444)
 def test_04_relocations_and_fail_closed_guards(self):
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(len(guards.main()['fail_closed_controls']),8)
if __name__=='__main__':unittest.main()
