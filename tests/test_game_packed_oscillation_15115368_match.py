"""Semantic C, real callbacks, both padders and an exact complete image."""
import unittest
from tools.experiments import game_packed_oscillation_15115368_match as context
class PackedOscillationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_symbolic_public_transfer(self):
        from tools.tests import game_packed_oscillation_15115368_match_symbolic as test
        test.main()
    def test_02_guest_and_real_sine(self):
        from tools.tests import game_packed_oscillation_15115368_match_guest as test
        test.main()
    def test_03_actual_installer_and_full_parent(self):
        from tools.tests import game_packed_oscillation_15115368_match_caller as test
        test.main()
    def test_04_native32_and_effective_controls(self):
        from tools.tests import game_packed_oscillation_15115368_match_native as test
        test.main()
    def test_05_both_padders_guards_rebases_and_faults(self):
        from tools.tests import game_packed_oscillation_15115368_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_packed_oscillation_15115368_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
