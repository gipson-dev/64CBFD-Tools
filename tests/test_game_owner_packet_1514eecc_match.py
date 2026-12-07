"""Typed owner packet: closed normalization, original nested copies and strict ELF."""
import unittest
from tools.experiments import game_owner_packet_1514eecc_match as context
class OwnerPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_interfaces_closed_frame_and_provider_extents(self):
        from tools.tests import game_owner_packet_1514eecc_match_interfaces as test
        test.main()
        from tools.tests import game_owner_packet_1514eecc_match_closed as test
        test.main()
        from tools.tests import game_owner_packet_1514eecc_match_providers as test
        test.main()
    def test_02_guest_original_nested_providers_and_copies(self):
        from tools.tests import game_owner_packet_1514eecc_match_guest as test
        test.main()
    def test_03_complete_parent_slot28_and_return_controls(self):
        from tools.tests import game_owner_packet_1514eecc_match_caller as test
        test.main()
    def test_04_native32_typed_caller_overlapping_copy_and_controls(self):
        from tools.tests import game_owner_packet_1514eecc_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_owner_packet_1514eecc_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_owner_packet_1514eecc_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
