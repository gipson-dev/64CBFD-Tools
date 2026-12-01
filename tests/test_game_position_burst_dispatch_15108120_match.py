import unittest
from tools.experiments import game_position_burst_dispatch_15108120_block as block,game_position_burst_dispatch_15108120_owner as owner,game_position_burst_dispatch_15108120_actual as actual,game_position_burst_dispatch_15108120_rebases as rebases,game_position_burst_dispatch_15108120_image as image
from tools.tests import game_position_burst_dispatch_15108120_guest as guest,game_position_burst_dispatch_15108120_native as native
class PositionBurstDispatchTests(unittest.TestCase):
 def test_01_symbolic_block_connected_chain_real_caller_and_SDK32(self):
  self.assertEqual(block.main()['checked_words'],42)
  self.assertEqual(guest.main()['executions'],692)
  self.assertEqual(native.main()['executions'],867)
 def test_02_both_padders_actual_recipe_independent_rebases_and_whole_image(self):
  self.assertEqual(owner.main()['checked_words'],42)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
