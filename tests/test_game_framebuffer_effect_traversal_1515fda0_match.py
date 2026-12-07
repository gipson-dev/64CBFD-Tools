"""Full framebuffer-effect traversal source, ABI and strict-image gates."""
import json,unittest
from tools.experiments import game_framebuffer_effect_traversal_1515fda0_match as source
from tools.tests import game_framebuffer_effect_traversal_1515fda0_match_abi as abi,game_framebuffer_effect_traversal_1515fda0_match_guest as guest,game_framebuffer_effect_traversal_1515fda0_match_native as native,game_framebuffer_effect_traversal_1515fda0_match_caller as caller,game_framebuffer_effect_traversal_1515fda0_match_providers as providers,game_framebuffer_effect_traversal_1515fda0_match_objects as objects,game_framebuffer_effect_traversal_1515fda0_match_rebases as rebases,game_framebuffer_effect_traversal_1515fda0_match_images as images
class FramebufferEffectTraversalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_original_ABI(self):abi.main()
    def test_02_guest_all_flags_and_mutations(self):guest.main()
    def test_03_SDK32_and_effective_controls(self):native.main()
    def test_04_real_caller_and_original_queries(self):caller.main();providers.main()
    def test_05_both_padders_and_owners(self):
        objects.main();r=json.loads((source.O/'objects-progress-v30.json').read_bytes());self.assertEqual((r['guards'],r['direct_words'],r['omissions'],r['insertions']),(59,50,8,16))
    def test_06_relocations_and_access_cuts(self):rebases.main()
    def test_07_actual_Make_and_whole_image(self):images.main()
if __name__=='__main__':unittest.main()
