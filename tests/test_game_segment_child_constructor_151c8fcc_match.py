import unittest
from tools.experiments import game_segment_child_constructor_151c8fcc_packet as p,game_segment_child_constructor_151c8fcc_normalization as normalization,game_segment_child_constructor_151c8fcc_owner as owner,game_segment_child_constructor_151c8fcc_actual as actual,game_segment_child_constructor_151c8fcc_rebases as rebases,game_segment_child_constructor_151c8fcc_image as image
from tools.tests import game_segment_child_constructor_151c8fcc_symbolic as symbolic,game_segment_child_constructor_151c8fcc_guest as guest,game_segment_child_constructor_151c8fcc_native as native,game_segment_child_constructor_151c8fcc_caller as caller
class SegmentChildConstructorTests(unittest.TestCase):
 def test_01_semantic_source_symbolic_guest_native_and_original_caller_ABI(self):
  self.assertTrue(normalization.main()['multiset_equal'])
  self.assertEqual(symbolic.main()['paths'],4)
  self.assertEqual(guest.main()['executions'],5504)
  self.assertEqual(native.main()['executions'],8256)
  self.assertEqual(caller.main()['original_caller_words'],587)
 def test_02_fresh_actual_owner_padders_rebases_and_every_image_byte(self):
  self.assertEqual(owner.main()['checked_normalization_words'],93)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
