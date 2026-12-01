import unittest
from tools.experiments import game_radial_oscillation_emitter_15159c08_block as block,game_radial_oscillation_emitter_15159c08_pool as pool,game_radial_oscillation_emitter_15159c08_owner as owner,game_radial_oscillation_emitter_15159c08_actual as actual,game_radial_oscillation_emitter_15159c08_rebases as rebases,game_radial_oscillation_emitter_15159c08_image as image
from tools.tests import game_radial_oscillation_emitter_15159c08_guest as guest,game_radial_oscillation_emitter_15159c08_native as native,game_radial_oscillation_emitter_15159c08_connected as connected
class RadialEmitterTests(unittest.TestCase):
 def test_01_symbolic_guest_native_and_original_caller(self):
  self.assertTrue(block.main()['normalization_proved'])
  self.assertEqual(guest.main()['executions'],864)
  self.assertEqual(native.main()['executions'],657)
  self.assertEqual(connected.main()['original_dispatcher_and_helper_executions'],384)
 def test_02_literal_owner_recipe_rebases_and_full_image(self):
  self.assertTrue(pool.main()['verified'])
  self.assertEqual(owner.main()['guard_rows'],34)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
