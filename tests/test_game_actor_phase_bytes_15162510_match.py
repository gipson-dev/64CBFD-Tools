"""Direct phase-byte callback and original registered dispatcher/provider paths."""
import json,subprocess,sys,unittest
from tools.experiments import game_actor_phase_bytes_15162510_match as context
class ActorPhaseByteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_phase_bytes_15162510_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_whole_owner_symbols_pools_both_padders_and_rebases(self):self.assertTrue(json.loads((context.O/'objects-v14.json').read_bytes())['passed'])
    def test_02_guest_registry_dispatcher_providers_aliases_and_fault_cuts(self):self.role('guest')
    def test_03_registry_word_and_caller_inventory(self):
        inv=json.loads((context.O/'inventory-v5.json').read_bytes());self.assertEqual(inv['actual_direct_callers'],[]);self.assertEqual(inv['exact_word_pointer_literals'],['0x22fbdc'])
        self.assertEqual(len(inv['original_providers']),2);self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for v in inv['original_providers'].values()))
    def test_04_defined_SDK32_domain_three_profiles_and_eight_controls(self):self.role('native')
    def test_05_SDK_and_correct_registered_callback_API(self):self.role('interfaces')
    def test_06_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
