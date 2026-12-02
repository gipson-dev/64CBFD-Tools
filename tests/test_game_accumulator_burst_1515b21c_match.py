import unittest
from tools.experiments import game_accumulator_burst_1515b21c_packet as p,game_accumulator_burst_1515b21c_contract as contract,game_accumulator_burst_1515b21c_block as block,game_accumulator_burst_1515b21c_owner as owner,game_accumulator_burst_1515b21c_actual as actual,game_accumulator_burst_1515b21c_rebases as rebases,game_accumulator_burst_1515b21c_image as image,game_accumulator_burst_1515b21c_pool as pool
from tools.tests import game_accumulator_burst_1515b21c_guest as guest,game_accumulator_burst_1515b21c_native as native,game_accumulator_burst_1515b21c_connected as connected
class AccumulatorBurstTests(unittest.TestCase):
 def test_01_semantics_guest_native_original_helpers_and_pool(self):
  p.prepare();self.assertEqual(len(contract.main()['eight_exact_constant_values_and_bindings']),8)
  self.assertTrue(block.main()['normalization_proved']);self.assertEqual(guest.main()['executions'],2424)
  self.assertEqual(native.main()['executions'],1818);self.assertEqual(connected.main()['executions'],1152)
  self.assertEqual(len(pool.main()['effective_controls']),19)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],130);self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
