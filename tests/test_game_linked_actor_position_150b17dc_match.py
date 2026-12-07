"""Linked-actor callback with parameterized FP dataflow, real selector and full image."""
import unittest
from tools.experiments import game_linked_actor_position_150b17dc_match as context
class LinkedActorPositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_original_interfaces_full_parent_and_structural_ABI(self):
        from tools.tests import game_linked_actor_position_150b17dc_match_interfaces as interfaces
        from tools.tests import game_linked_actor_position_150b17dc_match_entry as entry
        from tools.tests import game_linked_actor_position_150b17dc_match_static as static
        from tools.tests import game_linked_actor_position_150b17dc_match_abi as abi
        from tools.tests import game_linked_actor_position_150b17dc_match_structural as structural
        from tools.tests import game_linked_actor_position_150b17dc_match_ranges as ranges
        interfaces.main();entry.main();static.main();abi.main();structural.main();ranges.main()
    def test_02_guest_and_actual_selector(self):
        from tools.tests import game_linked_actor_position_150b17dc_match_guest as test
        test.main()
    def test_03_original_callback_and_effective_controls(self):
        from tools.tests import game_linked_actor_position_150b17dc_match_caller as test
        test.main()
    def test_04_native32_typed_providers_and_controls(self):
        from tools.tests import game_linked_actor_position_150b17dc_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_linked_actor_position_150b17dc_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_linked_actor_position_150b17dc_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
