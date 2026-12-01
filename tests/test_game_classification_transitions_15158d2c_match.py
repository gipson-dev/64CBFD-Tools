import unittest
from tools.experiments import game_classification_transitions_15158d2c_block as block,game_classification_transitions_15158d2c_owner as owner,game_classification_transitions_15158d2c_actual as actual,game_classification_transitions_15158d2c_rebases as rebases,game_classification_transitions_15158d2c_image as image
from tools.tests import game_classification_transitions_15158d2c_guest as guest,game_classification_transitions_15158d2c_native as native
class ClassificationTransitionsTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],10)
  self.assertEqual(guest.main()['executions'],520)
  self.assertEqual(native.main()['selected_executions'],780)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],10)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
