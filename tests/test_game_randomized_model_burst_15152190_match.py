"""Complete burst source, actual caller/provider, guarded objects and image."""
import json,subprocess,sys,unittest
from tools.experiments import game_randomized_model_burst_15152190_match as context
class RandomizedModelBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,n):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_randomized_model_burst_15152190_match_'+n],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+n+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_complete_owner_and_raw_sections(self):
        for n in('selection-v11','sections-v23'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_protocol_and_real_homes(self):self.role('guest')
    def test_03_real_SDK32_objects_O0_O2_O3(self):self.role('native')
    def test_04_twenty_six_effective_C_controls(self):self.role('controls')
    def test_05_SDK_layout_and_eight_lane_API(self):self.assertTrue(json.loads((context.O/'interfaces-v15.json').read_bytes())['passed'])
    def test_06_complete_actual177_word_caller(self):self.role('caller')
    def test_07_guard_failures_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_08_actual15_word_model_wrapper(self):
        self.role('providers');inv=json.loads((context.O/'inventory-v3.json').read_bytes())
        self.assertEqual(len(inv['original_providers']),4);self.assertEqual(len(inv['actual_direct_callers']),15)
        self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for v in inv['original_providers'].values()))
    def test_09_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
