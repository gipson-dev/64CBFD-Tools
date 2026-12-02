import unittest
from tools.experiments import game_ten_effect_burst_1515b674_packet as p,game_ten_effect_burst_1515b674_contract as contract,game_ten_effect_burst_1515b674_block as block,game_ten_effect_burst_1515b674_owner as owner,game_ten_effect_burst_1515b674_actual as actual,game_ten_effect_burst_1515b674_rebases as rebases,game_ten_effect_burst_1515b674_image as image,game_ten_effect_burst_1515b674_abi as abi,game_ten_effect_burst_1515b674_pool as pool
from tools.tests import game_ten_effect_burst_1515b674_guest as guest,game_ten_effect_burst_1515b674_native as native,game_ten_effect_burst_1515b674_connected as connected
class TenEffectBurstTests(unittest.TestCase):
 def test_01_semantics_guest_native_original_helpers_and_pool(self):
  p.prepare();self.assertEqual(len(contract.main()['five_exact_constant_values_and_bindings']),5)
  self.assertTrue(block.main()['normalization_proved']);self.assertEqual(guest.main()['executions'],564)
  self.assertEqual(native.main()['executions'],423);self.assertEqual(connected.main()['executions'],624)
  self.assertEqual(len(pool.main()['effective_controls']),11)
 def test_02_owner_dependent_recipe_rebases_and_full_image(self):
  self.assertEqual(abi.main()['all_raw_functions_and_bindings_unchanged'],45)
  self.assertEqual(owner.main()['guard_rows'],85);self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
