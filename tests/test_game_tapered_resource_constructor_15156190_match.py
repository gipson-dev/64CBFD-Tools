import unittest
from tools.experiments import game_tapered_resource_constructor_15156190_block as block,game_tapered_resource_constructor_15156190_owner as owner,game_tapered_resource_constructor_15156190_actual as actual,game_tapered_resource_constructor_15156190_rebases as rebases,game_tapered_resource_constructor_15156190_image as image
from tools.tests import game_tapered_resource_constructor_15156190_guest as guest,game_tapered_resource_constructor_15156190_native as native
class TaperedResourceConstructorTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],50)
  self.assertEqual(guest.main()['executions'],704)
  self.assertEqual(native.main()['selected_executions'],912)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],50)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
