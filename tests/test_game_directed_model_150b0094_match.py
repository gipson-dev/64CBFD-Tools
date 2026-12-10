"""Direction, real descriptor/attachment, SDK32, original caller window and image."""
import json,subprocess,sys,unittest
from tools.experiments import game_directed_model_150b0094_match as context
class DirectedModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,n):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_directed_model_150b0094_match_'+n],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+n+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_complete_owner_and_raw_sections(self):
        for n in('selection-v14','sections-v22'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_all139_guest_words_and_private_protocol(self):self.role('guest')
    def test_03_real_SDK32_objects_O0_O2_O3(self):self.role('native')
    def test_04_twenty_seven_effective_C_controls(self):self.role('controls')
    def test_05_SDK_ABIs_and_closed_FP_phases(self):
        self.assertTrue(json.loads((context.O/'interfaces-v16.json').read_bytes())['passed']);self.role('fp')
    def test_06_authentic35_word_caller_window(self):self.role('caller')
    def test_07_guard_failures_GNU_carry_rebases_and_access_cuts(self):self.role('objects')
    def test_08_actual_copy_and_unchanged_provider_boundaries(self):
        self.role('providers');inv=json.loads((context.O/'inventory-v3.json').read_bytes())
        self.assertEqual(len(inv['original_providers']),5)
        self.assertFalse(inv['original_providers']['func_1513264C']['current_complete_ELF_slot_equals_original'])
        self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for n,v in inv['original_providers'].items()if n!='func_1513264C'))
        self.assertEqual([v['function']for v in inv['actual_direct_callers']],['func_150265CC'])
        self.assertFalse(inv['actual_direct_callers'][0]['current_complete_ELF_slot_equals_original'])
    def test_09_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
