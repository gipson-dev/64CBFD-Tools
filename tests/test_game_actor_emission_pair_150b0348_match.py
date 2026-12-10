"""Actor snapshot, emission/burst descriptors, SDK32, actual providers and image."""
import json,subprocess,sys,unittest
from tools.experiments import game_actor_emission_pair_150b0348_match as context
class ActorEmissionPairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,n):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_emission_pair_150b0348_match_'+n],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+n+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_complete_owner_and_raw_sections(self):
        for n in('selection-v8','sections-v14'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_all177_guest_words_and_private_protocol(self):self.role('guest')
    def test_03_real_SDK32_objects_O0_O2_O3(self):self.role('native')
    def test_04_twenty_seven_effective_C_controls(self):self.role('controls')
    def test_05_SDK_ABIs_and_closed_initialization_schedule(self):
        self.assertTrue(json.loads((context.O/'interfaces-v12.json').read_bytes())['passed']);self.role('schedule')
    def test_06_authentic6_word_caller_window(self):self.role('caller')
    def test_07_guard_failures_GNU_carry_rebases_and_access_cuts(self):self.role('objects')
    def test_08_actual_copy_and_unchanged_provider_boundaries(self):
        self.role('providers');inv=json.loads((context.O/'inventory-v3.json').read_bytes())
        self.assertEqual(len(inv['original_providers']),2)
        self.assertTrue(inv['original_providers']['func_15153634']['current_complete_ELF_slot_equals_original'])
        self.assertFalse(inv['original_providers']['func_15152190']['current_complete_ELF_slot_equals_original'])
        self.assertEqual([v['function']for v in inv['actual_direct_callers']],['func_1507D754'])
        self.assertTrue(inv['actual_direct_callers'][0]['current_complete_ELF_slot_equals_original'])
    def test_09_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
