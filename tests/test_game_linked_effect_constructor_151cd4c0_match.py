import unittest
from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as p,game_linked_effect_constructor_151cd4c0_normalization as normalization,game_linked_effect_constructor_151cd4c0_owner as owner,game_linked_effect_constructor_151cd4c0_actual as actual,game_linked_effect_constructor_151cd4c0_rebases as rebases,game_linked_effect_constructor_151cd4c0_image as image
from tools.tests import game_linked_effect_constructor_151cd4c0_symbolic as symbolic,game_linked_effect_constructor_151cd4c0_guest as guest,game_linked_effect_constructor_151cd4c0_native as native,game_linked_effect_constructor_151cd4c0_caller as caller
class LinkedEffectConstructorTests(unittest.TestCase):
 def test_01_semantic_source_symbolic_guest_native_and_connected_caller(self):
  self.assertTrue(normalization.main()['closed_dataflow_instruction_multiset_equal'])
  self.assertEqual(symbolic.main()['paths'],2)
  self.assertEqual(guest.main()['executions'],1344)
  self.assertEqual(native.main()['executions'],2016)
  self.assertEqual(caller.main()['cases'],4032)
 def test_02_fresh_actual_owner_padders_rebases_and_every_image_byte(self):
  self.assertEqual(owner.main()['checked_normalization_words'],85)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
