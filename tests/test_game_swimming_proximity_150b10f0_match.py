"""Swimmer proximity recovery with typed ABI, actual Make and whole image."""
import unittest
from tools.experiments import game_swimming_proximity_150b10f0_match as context
class SwimmingProximityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_original_interfaces_and_full_parent_ABI(self):
        from tools.tests import game_swimming_proximity_150b10f0_match_interfaces as interfaces
        from tools.tests import game_swimming_proximity_150b10f0_match_entry as entry
        from tools.tests import game_swimming_proximity_150b10f0_match_static as static
        from tools.tests import game_swimming_proximity_150b10f0_match_abi as abi
        interfaces.main();entry.main();static.main();abi.main()
    def test_02_guest_and_actual_distance(self):
        from tools.tests import game_swimming_proximity_150b10f0_match_guest as test
        test.main()
    def test_03_original_callback_and_effective_controls(self):
        from tools.tests import game_swimming_proximity_150b10f0_match_caller as test
        test.main()
    def test_04_native32_actual_provider_and_controls(self):
        from tools.tests import game_swimming_proximity_150b10f0_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_swimming_proximity_150b10f0_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_swimming_proximity_150b10f0_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
