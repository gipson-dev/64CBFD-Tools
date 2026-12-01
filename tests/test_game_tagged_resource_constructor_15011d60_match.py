import unittest
from tools.experiments import game_tagged_resource_constructor_15011d60_schedule as schedule,game_tagged_resource_constructor_15011d60_owner as owner,game_tagged_resource_constructor_15011d60_actual as actual,game_tagged_resource_constructor_15011d60_rebases as rebases,game_tagged_resource_constructor_15011d60_image as image
from tools.tests import game_tagged_resource_constructor_15011d60_guest as guest,game_tagged_resource_constructor_15011d60_native as native
class TaggedResourceConstructorTests(unittest.TestCase):
 def test_01_closed_schedule_connected_guest_and_declared_native_objects(self):
  self.assertEqual(schedule.main()['differing_words'],14)
  self.assertEqual(guest.main()['executions'],2788)
  self.assertEqual(native.main()['executions'],1515)
 def test_02_both_padders_actual_recipe_relocations_and_entire_image(self):
  self.assertEqual(owner.main()['checked_schedule_words'],14)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
