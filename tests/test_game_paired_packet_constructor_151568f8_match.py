import unittest
from tools.experiments import game_paired_packet_constructor_151568f8_block as block,game_paired_packet_constructor_151568f8_owner as owner,game_paired_packet_constructor_151568f8_actual as actual,game_paired_packet_constructor_151568f8_rebases as rebases,game_paired_packet_constructor_151568f8_image as image
from tools.tests import game_paired_packet_constructor_151568f8_guest as guest,game_paired_packet_constructor_151568f8_native as native
class PairedPacketConstructorTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],0)
  self.assertEqual(guest.main()['executions'],608)
  self.assertEqual(native.main()['executions'],912)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],0)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
