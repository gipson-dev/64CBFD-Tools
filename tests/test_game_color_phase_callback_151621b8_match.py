"""Direct color-phase callback, actual registry parent and actual color provider."""
import json,subprocess,sys,unittest
from tools.experiments import game_color_phase_callback_151621b8_match as context
class ColorPhaseCallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_color_phase_callback_151621b8_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_whole_owner_symbols_pools_both_padders_and_rebases(self):self.assertTrue(json.loads((context.O/'objects-v19.json').read_bytes())['passed'])
    def test_02_guest_actual_registry_provider_aliases_and_access_cuts(self):self.role('guest')
    def test_03_actual_pointer_word_and_caller_API(self):
        data=json.loads((context.O/'inventory-v6.json').read_bytes());self.assertEqual(data['actual_direct_callers'],[]);self.assertEqual(data['exact_word_pointer_literals'],['0x22f020'])
        self.assertEqual(data['registered_callback']['actual_C_callback_API'],'void(struct260*)');self.assertEqual(len(data['original_providers']),3)
        self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for v in data['original_providers'].values()))
    def test_04_defined_SDK32_four_TUs_three_profiles_eight_controls(self):self.role('native')
    def test_05_SDK_registry_and_shared_submit_ABI(self):self.role('interfaces')
    def test_06_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
