import unittest
from tools.experiments import game_actor_movement_reset_150235dc_owner as owner,game_actor_movement_reset_150235dc_link as link,game_actor_movement_reset_150235dc_image as image,game_actor_movement_reset_150235dc_rebases as rebases,game_actor_movement_reset_150235dc_normalization as normalization
from tools.tests import game_actor_movement_reset_150235dc_guest as guest,game_actor_movement_reset_150235dc_caller as caller,game_actor_movement_reset_150235dc_native as native,game_actor_movement_reset_150235dc_guards as guards
class ActorMovementResetTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_callback_faults(self):
  self.assertEqual(guest.main()['executions'],1248);self.assertEqual(caller.main()['executions'],24)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],744)
 def test_04_relocations_and_guards(self):
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(len(guards.main()['fail_closed_controls']),8)
if __name__=='__main__':unittest.main()
