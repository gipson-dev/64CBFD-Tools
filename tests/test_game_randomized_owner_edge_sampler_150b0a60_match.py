import unittest
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as p,game_randomized_owner_edge_sampler_150b0a60_block as block,game_randomized_owner_edge_sampler_150b0a60_abi as abi,game_randomized_owner_edge_sampler_150b0a60_owner as owner,game_randomized_owner_edge_sampler_150b0a60_actual as actual,game_randomized_owner_edge_sampler_150b0a60_rebases as rebases,game_randomized_owner_edge_sampler_150b0a60_image as image
from tools.tests import game_randomized_owner_edge_sampler_150b0a60_guest as guest,game_randomized_owner_edge_sampler_150b0a60_native as native,game_randomized_owner_edge_sampler_150b0a60_connected as connected
class RandomizedOwnerEdgeSamplerTests(unittest.TestCase):
 def test_01_ABI_semantics_native_and_original_caller(self):
  p.prepare();self.assertEqual(abi.main()['ABI'],'void (u8 *, u8 *, f32 *, f32 *, f32 *, s16 *)');self.assertEqual(block.main()['guard_rows'],5)
  self.assertEqual(guest.main()['executions'],4752);self.assertEqual(native.main()['executions'],2898);self.assertEqual(connected.main()['executions'],312)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],5);self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
