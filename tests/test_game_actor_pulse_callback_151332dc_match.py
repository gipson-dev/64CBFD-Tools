"""Actor pulse callback: all-path spills, literal trig/copy and strict image."""
import json,unittest
from tools.experiments import game_actor_pulse_callback_151332dc_match as context
class ActorPulseCallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_interface_and_all_path_spill_proof(self):
        for n in('inventory-v2','interfaces-v3','static-v12','selection-v13'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_actual_trig_and_copy(self):
        from tools.tests import game_actor_pulse_callback_151332dc_match_guest as test
        test.main()
    def test_03_complete_lifetime_dispatcher(self):
        from tools.tests import game_actor_pulse_callback_151332dc_match_caller as test
        test.main()
    def test_04_native32_live_mutations_and_controls(self):
        from tools.tests import game_actor_pulse_callback_151332dc_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_actor_pulse_callback_151332dc_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_actor_pulse_callback_151332dc_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
