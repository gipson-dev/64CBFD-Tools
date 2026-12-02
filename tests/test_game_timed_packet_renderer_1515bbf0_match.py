import unittest
from tools.experiments import game_timed_packet_renderer_1515bbf0_block as block,game_timed_packet_renderer_1515bbf0_owner as owner,game_timed_packet_renderer_1515bbf0_actual as actual,game_timed_packet_renderer_1515bbf0_rebases as rebases,game_timed_packet_renderer_1515bbf0_image as image
from tools.tests import game_timed_packet_renderer_1515bbf0_guest as guest,game_timed_packet_renderer_1515bbf0_native as native
class PacketRendererTests(unittest.TestCase):
 def test_01_symbolic_guest_native_and_original_caller(self):
  self.assertTrue(block.main()['normalization_proved'])
  self.assertEqual(guest.main()['executions'],2048)
  self.assertEqual(native.main()['executions'],1314)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],24)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
