import unittest
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as p,game_actor_lifetime_dispatch_151321d0_block as block,game_actor_lifetime_dispatch_151321d0_abi as abi,game_actor_lifetime_dispatch_151321d0_owner as owner,game_actor_lifetime_dispatch_151321d0_actual as actual,game_actor_lifetime_dispatch_151321d0_rebases as rebases,game_actor_lifetime_dispatch_151321d0_image as image
from tools.tests import game_actor_lifetime_dispatch_151321d0_guest as guest,game_actor_lifetime_dispatch_151321d0_native as native
class ActorLifetimeDispatchTests(unittest.TestCase):
 def test_01_ABI_guest_native_and_original_caller(self):
  p.prepare();self.assertEqual(block.main()['guard_rows'],44);self.assertEqual(abi.main()['ABI'],'void (u8 *)');self.assertEqual(guest.main()['executions'],18344);self.assertEqual(native.main()['executions'],7374)
 def test_02_direct_owners_actual_recipe_rebases_and_image(self):
  self.assertEqual(owner.main()['guard_rows'],44);self.assertEqual(actual.main()['actual_Make_commands'],5);self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
