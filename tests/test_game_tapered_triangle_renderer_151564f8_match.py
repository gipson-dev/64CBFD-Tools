import unittest
from tools.experiments import game_tapered_triangle_renderer_151564f8_block as block,game_tapered_triangle_renderer_151564f8_owner as owner,game_tapered_triangle_renderer_151564f8_actual as actual,game_tapered_triangle_renderer_151564f8_rebases as rebases,game_tapered_triangle_renderer_151564f8_image as image
from tools.tests import game_tapered_triangle_renderer_151564f8_guest as guest,game_tapered_triangle_renderer_151564f8_native as native
class TaperedTriangleRendererTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],108)
  self.assertEqual(guest.main()['executions'],3136)
  self.assertEqual(native.main()['executions'],4704)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],108)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
