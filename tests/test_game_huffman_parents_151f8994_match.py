import unittest
from tools.experiments import game_huffman_parents_151f8994_qualify_owner as owner,game_huffman_parents_151f8994_private_image as image,game_huffman_parents_151f8994_image_controls as controls
from tools.tests import game_huffman_parents_151f8994_guest as guest,game_huffman_parents_151f8994_faults as faults,game_huffman_parents_151f8994_caller as caller
class HuffmanParentsTests(unittest.TestCase):
 def test_01_owner_actual_Make_image_and_controls(self):
  self.assertEqual(owner.main()['neighbors'],4);self.assertEqual(image.main()['whole_image_exclusions'],0);self.assertEqual(len(controls.main()['effective_controls']),3)
 def test_02_original_children_and_public_model(self):self.assertEqual(guest.main()['executions'],17408)
 def test_03_fault_prefixes_traps_and_controls(self):self.assertEqual(faults.main()['fired_access_prefixes'],298)
 def test_04_original_caller_arguments_and_result(self):self.assertEqual(caller.main()['executions'],40)
if __name__=='__main__':unittest.main()
