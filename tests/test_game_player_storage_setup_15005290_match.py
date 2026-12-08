"""Player storage setup: ABI, symbolic transfers, guest/native and full image."""
import json,unittest
from tools.experiments import game_player_storage_setup_15005290_match as context
class PlayerStorageSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_interface_and_transfer_proof(self):
        for n in ('inventory-v2','interfaces-v5','static-v10','selection-v11','final-source-v23'):
            self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_allocator_wrapper(self):
        from tools.tests import game_player_storage_setup_15005290_match_guest as checks
        checks.main()
    def test_03_complete_original_scene_setup_caller(self):
        from tools.tests import game_player_storage_setup_15005290_match_caller as checks
        checks.main()
    def test_04_native32_SDK_and_controls(self):
        from tools.tests import game_player_storage_setup_15005290_match_native as checks
        checks.main()
    def test_05_generic_padder_guards_links_and_cuts(self):
        from tools.tests import game_player_storage_setup_15005290_match_objects as checks
        checks.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_player_storage_setup_15005290_match_images as checks
        checks.main()
if __name__=='__main__':unittest.main()
