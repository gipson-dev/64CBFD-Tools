import unittest
from tools.experiments import game_ground_ring_spawner_1515af90_packet as p,game_ground_ring_spawner_1515af90_contract as contract,game_ground_ring_spawner_1515af90_block as block,game_ground_ring_spawner_1515af90_owner as owner,game_ground_ring_spawner_1515af90_actual as actual,game_ground_ring_spawner_1515af90_rebases as rebases,game_ground_ring_spawner_1515af90_image as image,game_ground_ring_spawner_1515af90_abi as abi
from tools.tests import game_ground_ring_spawner_1515af90_guest as guest,game_ground_ring_spawner_1515af90_native as native,game_ground_ring_spawner_1515af90_connected as connected,game_ground_ring_spawner_1515af90_collision as collision
class GroundSpawnerTests(unittest.TestCase):
 def test_01_semantics_guest_native_original_helpers_and_caller(self):
  p.prepare();self.assertEqual(len(contract.main()['six_exact_constant_values_and_bindings']),6)
  self.assertTrue(block.main()['normalization_proved']);self.assertEqual(guest.main()['executions'],1108)
  self.assertEqual(native.main()['executions'],816);self.assertEqual(connected.main()['executions'],1280)
  self.assertTrue(collision.main()['all_statically_reachable_words_reached'])
 def test_02_owner_dependent_recipe_rebases_and_full_image(self):
  self.assertEqual(abi.main()['all_raw_functions_and_bindings_unchanged'],45)
  self.assertEqual(owner.main()['guard_rows'],76);self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
