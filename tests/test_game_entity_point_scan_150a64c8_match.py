"""Point entity scan: complete ABI, caller, guest/native and every-byte image gates."""
import json,unittest
from tools.experiments import game_entity_point_scan_150a64c8_match as source
from tools.tests import game_entity_point_scan_150a64c8_match_guest as guest,game_entity_point_scan_150a64c8_match_native as native,game_entity_point_scan_150a64c8_match_rebases as rebases,game_entity_point_scan_150a64c8_match_images as images
class EntityPointScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_proof_owners_and_callers(self):
        p=json.loads((source.O/'ABI-qualification-v5.json').read_bytes());o=json.loads((source.O/'objects-qualification-v6.json').read_bytes())
        self.assertEqual(len(p['callers']),2);self.assertEqual((o['guards'],o['direct_words'],o['omissions']),(10,5,1));self.assertEqual(o['caller_functions_fixed'],14)
    def test_02_connected_guest(self):guest.main()
    def test_03_SDK32_forwarding(self):native.main()
    def test_04_relocations_and_provider_controls(self):rebases.main()
    def test_05_strict_image_and_inventory(self):images.prepare_images();images.main()
if __name__=='__main__':unittest.main()
