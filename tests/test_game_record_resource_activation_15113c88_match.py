import unittest
from tools.experiments import game_record_resource_activation_15113c88_packet as p,game_record_resource_activation_15113c88_block as block,game_record_resource_activation_15113c88_abi as abi,game_record_resource_activation_15113c88_caller as caller,game_record_resource_activation_15113c88_owner as owner,game_record_resource_activation_15113c88_actual as actual,game_record_resource_activation_15113c88_rebases as rebases,game_record_resource_activation_15113c88_image as image
from tools.tests import game_record_resource_activation_15113c88_guest as guest,game_record_resource_activation_15113c88_native as native,game_record_resource_activation_15113c88_connected as connected
class RecordResourceActivationTests(unittest.TestCase):
 def test_01_ABI_proof_semantics_native_and_original_caller(self):
  p.prepare();self.assertEqual(abi.main()['ABI'],'void (void)');self.assertEqual(block.main()['guard_rows'],19)
  self.assertEqual(guest.main()['executions'],11504);self.assertEqual(native.main()['executions'],8628);self.assertEqual(connected.main()['executions'],32)
 def test_02_both_owners_recipe_rebases_and_complete_image(self):
  self.assertEqual(owner.main()['guard_rows'],19);self.assertEqual(caller.main()['all_raw_function_bodies_and_bindings_unchanged'],16)
  self.assertEqual(actual.main()['actual_Make_commands'],8);self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
