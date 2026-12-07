"""Exact resampler source, guest/native ABI, owner and complete-image gates."""
import unittest
from tools.experiments import game_framebuffer_resampler_150ce450_match as context
from tools.tests import game_framebuffer_resampler_150ce450_match_guest as guest,game_framebuffer_resampler_150ce450_match_native as native,game_framebuffer_resampler_150ce450_match_objects as objects,game_framebuffer_resampler_150ce450_match_images as images
class FramebufferResamplerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_guest_maps_callbacks_and_original_copy(self):guest.main()
    def test_02_native32_aliases_and_effective_controls(self):native.main()
    def test_03_ABI_padders_rebases_and_access_cuts(self):objects.main()
    def test_04_actual_Make_and_complete_image(self):images.main()
if __name__=='__main__':unittest.main()
