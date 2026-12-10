"""Original constructor,124-byte descriptor, SDK32 and complete image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_pulse_model_constructor_151b5bf0_match as context
class PulseModelConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_pulse_model_constructor_151b5bf0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_fresh_full_owner_and_complete_raw_sections(self):
        for n in('selection-v12','sections-v18'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest14_lanes_actual_wrapper_and_copy(self):self.role('guest')
    def test_03_SDK32_constructor_and_wrapper_O0_O2_O3(self):self.role('native')
    def test_04_twentyone_effective_C_semantic_negatives(self):self.role('controls')
    def test_05_canonical_ABI_and_static_product_update_association(self):self.assertTrue(json.loads((context.O/'interfaces-v13.json').read_bytes())['passed'])
    def test_06_all_guard_failures_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_07_CORE_unchanged_unmatched_and_uncredited(self):
        inv=json.loads((context.O/'inventory-v7.json').read_bytes());self.assertEqual(len(inv['original_providers']),2)
        self.assertFalse(inv['actual_direct_callers']);self.assertFalse(inv['exact_word_pointer_literals'])
        i=json.loads((context.O/'interfaces-v13.json').read_bytes());self.assertFalse(i['complete_original_captures']['func_1513264C']['current_complete_ELF_slot_equals_original'])
        self.assertTrue(i['complete_original_captures']['func_151B5E94']['current_complete_ELF_slot_equals_original'])
    def test_08_independent_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
