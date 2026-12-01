import unittest
from tools.experiments import game_resource_oscillation_151596bc_block as block,game_resource_oscillation_151596bc_owner as owner,game_resource_oscillation_151596bc_actual as actual,game_resource_oscillation_151596bc_rebases as rebases,game_resource_oscillation_151596bc_image as image
from tools.tests import game_resource_oscillation_151596bc_guest as guest,game_resource_oscillation_151596bc_native as native
class ResourceOscillationTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],0)
  self.assertEqual(guest.main()['executions'],1030)
  self.assertEqual(native.main()['selected_executions'],1545)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],0)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
