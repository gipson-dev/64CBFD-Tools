"""Complete callback, both callers, actual SDK, neighbor, native32 and strict image."""
import json,subprocess,sys,unittest
from tools.experiments import game_callback_effect_pair_15070d24_match as context
class CallbackEffectPairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_callback_effect_pair_15070d24_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_complete_generic_owner_isolated_generated_root_and10_rejects(self):self.assertTrue(json.loads((context.O/'objects-v15.json').read_bytes())['passed'])
    def test_02_actual_SDK_layout_provider_signatures_and50_rejects(self):self.role('interfaces')
    def test_03_complete_guest143_words_and145_cuts(self):self.role('guest')
    def test_04_both_complete_callers2048_cases(self):self.role('callers')
    def test_05_native32_three_profiles15_defined_controls(self):self.role('native')
    def test_06_actual_Header_neighbor_guest_native_and5_controls(self):self.role('neighbor')
    def test_07_both_changed_matrix_forwarding_windows(self):self.role('forwarding')
    def test_08_actual_table_helpers_and_constant_vectors(self):self.assertTrue(json.loads((context.O/'inventory-v17.json').read_bytes())['passed'])
    def test_09_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
