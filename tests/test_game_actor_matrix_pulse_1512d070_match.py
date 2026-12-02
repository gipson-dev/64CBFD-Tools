import unittest
from tools.experiments import game_actor_matrix_pulse_1512d070_packet as p,game_actor_matrix_pulse_1512d070_block as block,game_actor_matrix_pulse_1512d070_abi as abi,game_actor_matrix_pulse_1512d070_owner as owner,game_actor_matrix_pulse_1512d070_actual as actual,game_actor_matrix_pulse_1512d070_rebases as rebases,game_actor_matrix_pulse_1512d070_image as image
from tools.tests import game_actor_matrix_pulse_1512d070_guest as guest,game_actor_matrix_pulse_1512d070_native as native
class ActorMatrixPulseTests(unittest.TestCase):
 def test_01_ABI_guest_native_and_original_caller(self):
  p.prepare();self.assertEqual(block.main()['guard_rows'],2);self.assertEqual(abi.main()['ABI'],'void (u8 *)');self.assertEqual(guest.main()['executions'],4624);self.assertEqual(native.main()['executions'],3252)
 def test_02_direct_owners_actual_recipe_rebases_and_image(self):
  self.assertEqual(owner.main()['guard_rows'],2);self.assertEqual(actual.main()['actual_Make_commands'],3);self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
