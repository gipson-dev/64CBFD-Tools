"""Position setup: direct original identity, ABI, execution and complete image."""
import json,unittest
from tools.experiments import game_player_position_setup_15005818_match as context
class PlayerPositionSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_direct_original_and_interface(self):
        for n in('inventory-v1','interfaces-v6','direct-selection-v17'):
            self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_position(self):
        from tools.tests import game_player_position_setup_15005818_match_guest as checks
        checks.main()
    def test_03_native32_SDK_and_controls(self):
        from tools.tests import game_player_position_setup_15005818_match_native as checks
        checks.main()
    def test_04_complete_original_caller(self):
        from tools.tests import game_player_position_setup_15005818_match_caller as checks
        checks.main()
    def test_05_rebases_and_access_cuts(self):
        from tools.tests import game_player_position_setup_15005818_match_objects as checks
        checks.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_player_position_setup_15005818_match_images as checks
        checks.main()
if __name__=='__main__':unittest.main()
