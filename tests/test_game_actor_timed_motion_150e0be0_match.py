import unittest
from tools.experiments import game_actor_timed_motion_150e0be0_owner as owner,game_actor_timed_motion_150e0be0_link as link,game_actor_timed_motion_150e0be0_image as image,game_actor_timed_motion_150e0be0_rebases as rebases
from tools.tests import game_actor_timed_motion_150e0be0_guest as guest,game_actor_timed_motion_150e0be0_caller as caller,game_actor_timed_motion_150e0be0_native as native
class TimedMotionTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_callback_faults(self):
  self.assertEqual(guest.main()['executions'],2400);self.assertEqual(caller.main()['executions'],48)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],1776)
 def test_04_relocations(self):self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
