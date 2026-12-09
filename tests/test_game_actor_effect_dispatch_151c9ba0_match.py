"""Original switch, live reset mutations, SDK32 and unchanged linked image."""
import json,subprocess,sys,unittest
from tools.experiments import game_actor_effect_dispatch_151c9ba0_match as context
class ActorEffectDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_effect_dispatch_151c9ba0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_fresh_owner_switch_table_and_alias_bindings(self):self.assertTrue(json.loads((context.O/'selection-v15.json').read_bytes())['passed'])
    def test_02_guest_all146_words_and_actual_reset(self):self.role('guest')
    def test_03_SDK32_strict_aliasing_LTO_and_trap_UBSan(self):self.role('native')
    def test_04_nine_effective_C_semantic_negatives(self):self.role('controls')
    def test_05_all4_original_caller_interfaces(self):self.assertTrue(json.loads((context.O/'interfaces-v20.json').read_bytes())['passed'])
    def test_06_guard_failures_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_07_opaque_stub_and_all11_providers_uncredited(self):
        inventory=json.loads((context.O/'inventory-v3.json').read_bytes());self.assertEqual(len(inventory['original_providers']),11)
        self.assertFalse(inventory['original_providers']['func_151CAD28']['current_complete_ELF_slot_equals_original'])
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
