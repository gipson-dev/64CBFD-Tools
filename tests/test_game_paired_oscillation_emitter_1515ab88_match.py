import unittest
from tools.experiments import game_paired_oscillation_emitter_1515ab88_block as block,game_paired_oscillation_emitter_1515ab88_pool as pool,game_paired_oscillation_emitter_1515ab88_owner as owner,game_paired_oscillation_emitter_1515ab88_actual as actual,game_paired_oscillation_emitter_1515ab88_rebases as rebases,game_paired_oscillation_emitter_1515ab88_image as image
from tools.tests import game_paired_oscillation_emitter_1515ab88_guest as guest,game_paired_oscillation_emitter_1515ab88_native as native,game_paired_oscillation_emitter_1515ab88_connected as connected
class PairedEmitterTests(unittest.TestCase):
 def test_01_symbolic_guest_native_and_original_caller(self):
  self.assertTrue(block.main()['normalization_proved'])
  self.assertEqual(guest.main()['executions'],1296)
  self.assertEqual(native.main()['executions'],981)
  self.assertEqual(connected.main()['original_dispatcher_and_helper_executions'],384)
 def test_02_literal_owner_recipe_rebases_and_full_image(self):
  self.assertTrue(pool.main()['verified'])
  self.assertEqual(owner.main()['guard_rows'],13)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
