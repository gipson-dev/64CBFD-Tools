"""Timed palette overlay: full source, both owners, helpers and strict image."""
import json,unittest
from tools.experiments import game_timed_palette_overlay_1517f564_match as source
from tools.tests import game_timed_palette_overlay_1517f564_match_guest as guest,game_timed_palette_overlay_1517f564_match_complete as complete,game_timed_palette_overlay_1517f564_match_native as native,game_timed_palette_overlay_1517f564_match_rebases as rebases,game_timed_palette_overlay_1517f564_match_images as images
class TimedPaletteOverlayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_proof_owners_and_caller(self):
        p=json.loads((source.O/'symbolic-qualification-v7.json').read_bytes());o=json.loads((source.O/'objects-qualification-v10.json').read_bytes());c=json.loads((source.O/'caller-qualification-v14.json').read_bytes())
        self.assertEqual((p['partitions'],p['direct_words'],p['guard_words']),(259,94,17));self.assertEqual(o['real_raw_and_padded_neighbors_fixed'],27);self.assertTrue(c['all_return_FPRs_equal_without_ABI_dead_register_allowance'])
    def test_02_complete_guest(self):guest.main();complete.main()
    def test_03_SDK32_defined_paths(self):native.main()
    def test_04_relocations(self):rebases.main()
    def test_05_strict_image(self):images.main()
if __name__=='__main__':unittest.main()
