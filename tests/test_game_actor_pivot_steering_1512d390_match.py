import unittest
from tools.experiments import game_actor_pivot_steering_1512d390_packet as p,game_actor_pivot_steering_1512d390_abi as abi,game_actor_pivot_steering_1512d390_owner as owner,game_actor_pivot_steering_1512d390_actual as actual,game_actor_pivot_steering_1512d390_rebases as rebases,game_actor_pivot_steering_1512d390_image as image
from tools.tests import game_actor_pivot_steering_1512d390_guest as guest,game_actor_pivot_steering_1512d390_native as native
class ActorPivotSteeringTests(unittest.TestCase):
 def test_01_ABI_guest_native_and_original_caller(self):
  p.prepare();self.assertEqual(abi.main()['ABI'],'void (u8 *)');self.assertEqual(guest.main()['executions'],6312);self.assertEqual(native.main()['executions'],4704)
 def test_02_direct_owners_actual_recipe_rebases_and_image(self):
  self.assertEqual(owner.main()['guard_rows'],0);self.assertEqual(actual.main()['actual_Make_commands'],3);self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
