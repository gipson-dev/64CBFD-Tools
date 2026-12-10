"""Actor burst packets, actual callers/factory, SDK32 and complete image."""
import json,subprocess,sys,unittest
from tools.experiments import game_actor_burst_150aeeb0_match as context
class ActorBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_burst_150aeeb0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_full_owner_sections_and_legacy_caller(self):
        for name in ('selection-v20','sections-v28','caller-v26'):self.assertTrue(json.loads((context.O/(name+'.json')).read_bytes())['passed'])
    def test_02_guest_angles_live_positions_and_persistent_packets(self):self.role('guest')
    def test_03_SDK32_root_and_typed_caller_O0_O2_O3(self):self.role('native')
    def test_04_twenty_two_effective_C_semantic_controls(self):self.role('controls')
    def test_05_packet_layouts_and_minimum_caller_provider_ABIs(self):
        self.assertTrue(json.loads((context.O/'interfaces-v24.json').read_bytes())['passed'])
        self.assertTrue(json.loads((context.O/'providers-v27.json').read_bytes())['passed'])
    def test_06_both_original_callers_factory_and_byte_copy(self):self.role('connected')
    def test_07_guards_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_08_existing_providers_and_callers_remain_exact_uncredited(self):
        inv=json.loads((context.O/'inventory-v7.json').read_bytes())
        self.assertEqual(len(inv['original_providers']),4)
        self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for v in inv['original_providers'].values()))
        self.assertEqual([v['function']for v in inv['actual_direct_callers']],['func_1506F17C','func_15171BF4'])
        self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for v in inv['actual_direct_callers']))
        meta=json.loads((context.O/'providers-v27.json').read_bytes())
        self.assertTrue(all(v['current_complete_slot_retail_exact']for v in meta['captures'].values()))
    def test_09_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
