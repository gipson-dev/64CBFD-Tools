import unittest
from tools.experiments import game_registered_model_renderer_15157420_block as block,game_registered_model_renderer_15157420_owner as owner,game_registered_model_renderer_15157420_actual as actual,game_registered_model_renderer_15157420_rebases as rebases,game_registered_model_renderer_15157420_image as image
from tools.tests import game_registered_model_renderer_15157420_guest as guest,game_registered_model_renderer_15157420_native as native
class RegisteredModelRendererTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],103)
  self.assertEqual(guest.main()['executions'],2176)
  self.assertEqual(native.main()['selected_executions'],3264)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],103)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
