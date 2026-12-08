"""Player record setup: ABI, symbolic transfers, guest/native and whole image."""
import json,unittest
from tools.experiments import game_player_record_setup_150054c4_match as context
class PlayerRecordSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_interface_and_transfer_proof(self):
        for n in ('inventory-v1','callbacks-v5','interfaces-v7','transfer-v14','selection-v15','final-source-v20'):
            self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_initializer(self):
        from tools.tests import game_player_record_setup_150054c4_match_guest as checks
        checks.main()
    def test_03_native32_SDK_and_controls(self):
        from tools.tests import game_player_record_setup_150054c4_match_native as checks
        checks.main()
    def test_04_complete_original_callers(self):
        from tools.tests import game_player_record_setup_150054c4_match_caller as checks
        checks.main()
    def test_05_guards_links_and_access_cuts(self):
        from tools.tests import game_player_record_setup_150054c4_match_objects as checks
        checks.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_player_record_setup_150054c4_match_images as checks
        checks.main()
if __name__=='__main__':unittest.main()
