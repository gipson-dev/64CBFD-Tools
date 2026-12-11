"""Complete effect root, caller, ABI, guarded objects, native32 and strict image."""
import json,subprocess,sys,unittest
from tools.experiments import game_resource_effect_pair_150ebc80_match as context
class ResourceEffectPairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_resource_effect_pair_150ebc80_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_both_padders_closed_FP_cycle_rebases_and14_rejects(self):self.assertTrue(json.loads((context.O/'objects-v8.json').read_bytes())['passed'])
    def test_02_actual_SDK_types_layout_and38_rejects(self):self.role('interfaces')
    def test_03_guest_complete_memory_and98_access_cuts(self):self.role('guest')
    def test_04_complete_actual100word_query_caller(self):self.role('caller')
    def test_05_native32_three_profiles_twelve_defined_controls(self):self.role('native')
    def test_06_actual_helper_inventory_and_global_bits(self):self.assertTrue(json.loads((context.O/'inventory-v11.json').read_bytes())['passed'])
    def test_07_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
