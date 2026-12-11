"""Full selector, symbolic roles, typed callers, native32 and complete image."""
import json,subprocess,sys,unittest
from tools.experiments import game_actor_effect_selector_15070f60_match as context
class ActorEffectSelectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_effect_selector_15070f60_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_complete_owner_both_root_padders_and112_rejects(self):self.assertTrue(json.loads((context.O/'objects-v17.json').read_bytes())['passed'])
    def test_02_all180_direct_unsequenced_body_rejected_native(self):self.assertTrue(json.loads((context.O/'order-native-v13.json').read_bytes())['passed'])
    def test_03_actual_SDK_30_layout_pins_and62_ABI_rejects(self):self.role('interfaces')
    def test_04_complete180word_guest1250_cases_and165_cuts(self):self.role('guest')
    def test_05_both_actual9word_callers1536_cases(self):self.role('callers')
    def test_06_native1243_cases_three_profiles18_defined_controls(self):self.role('native')
    def test_07_symbolic_all_paths_full_private_frames_and8_controls(self):self.assertTrue(json.loads((context.O/'symbolic-v15.json').read_bytes())['passed'])
    def test_08_actual_call_table_consumers_and_original_vectors(self):self.assertTrue(json.loads((context.O/'inventory-v18.json').read_bytes())['passed'])
    def test_09_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
