import unittest
from tools.experiments import game_record_display_list_renderer_151582c8_block as block,game_record_display_list_renderer_151582c8_pool as pool,game_record_display_list_renderer_151582c8_owner as owner,game_record_display_list_renderer_151582c8_actual as actual,game_record_display_list_renderer_151582c8_rebases as rebases,game_record_display_list_renderer_151582c8_image as image
from tools.tests import game_record_display_list_renderer_151582c8_guest as guest,game_record_display_list_renderer_151582c8_native as native
class RecordRendererTests(unittest.TestCase):
 def test_01_symbolic_guest_native_and_original_caller(self):
  self.assertTrue(block.main()['normalization_proved'])
  self.assertEqual(guest.main()['executions'],2048)
  self.assertEqual(native.main()['executions'],1371)
 def test_02_literal_owner_recipe_rebases_and_full_image(self):
  self.assertTrue(pool.main()['verified'])
  self.assertEqual(owner.main()['guard_rows'],41)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
