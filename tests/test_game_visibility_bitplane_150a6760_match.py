"""Visibility decoder: full loop, owner, guest, SDK32, alias and relocation gates."""
import json,unittest
from tools.experiments import game_visibility_bitplane_150a6760_match as source
from tools.tests import game_visibility_bitplane_150a6760_match_guest as guest,game_visibility_bitplane_150a6760_match_native as native,game_visibility_bitplane_150a6760_match_aliases as aliases,game_visibility_bitplane_150a6760_match_caller as caller,game_visibility_bitplane_150a6760_match_rebases as rebases
class VisibilityDecoderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_owner_and_induction(self):
        proof=json.loads((source.O/'closed-phase-proof-v6.json').read_bytes());obj=json.loads((source.O/'objects-qualification-v9.json').read_bytes())
        self.assertEqual(proof['partitions'],75);self.assertEqual((proof['original_words_covered'],proof['raw_words_covered']),(62,65))
        self.assertEqual((obj['target_guards'],obj['target_omissions'],obj['real_raw_and_padded_neighbors_fixed']),(63,3,15))
    def test_02_guest(self):guest.main()
    def test_03_native(self):native.main()
    def test_04_aliases(self):aliases.main()
    def test_05_caller(self):caller.main()
    def test_06_relocations(self):rebases.main()
if __name__=='__main__':unittest.main()
