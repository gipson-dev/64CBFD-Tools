"""Exact depth-clear source, command words, real caller window and complete image."""
import unittest
from tools.experiments import game_depth_clear_151106a8_match as context
from tools.tests import game_depth_clear_151106a8_match_guest as guest,game_depth_clear_151106a8_match_native as native,game_depth_clear_151106a8_match_objects as objects,game_depth_clear_151106a8_match_images as images
class DepthClearTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_guest_commands_helpers_and_caller_window(self):guest.main()
    def test_02_native32_words_cursor_and_effective_controls(self):native.main()
    def test_03_ABI_padders_rebases_and_access_cuts(self):objects.main()
    def test_04_actual_Make_and_complete_image(self):images.main()
if __name__=='__main__':unittest.main()
