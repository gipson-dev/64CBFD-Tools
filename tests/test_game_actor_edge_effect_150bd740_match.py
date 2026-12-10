"""Actor edge effects, escaped vectors, SDK32 and complete image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_actor_edge_effect_150bd740_match as context
class ActorEdgeEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_edge_effect_150bd740_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_full_owner_and_raw_sections(self):
        for name in ('selection-v12','sections-v25'):self.assertTrue(json.loads((context.O/(name+'.json')).read_bytes())['passed'])
    def test_02_guest_points_matrix_reloads_and_private_values(self):self.role('guest')
    def test_03_SDK32_root_and_typed_caller_O0_O2_O3(self):self.role('native')
    def test_04_nineteen_effective_C_semantic_controls(self):self.role('controls')
    def test_05_existing_caller_ABI_and_callback_table(self):
        self.assertTrue(json.loads((context.O/'interfaces-v21.json').read_bytes())['passed'])
        self.assertTrue(json.loads((context.O/'providers-v16.json').read_bytes())['passed'])
    def test_06_actual_line_dispatcher_and_escaped_parent_vectors(self):self.role('connected')
    def test_07_guards_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_08_other_functions_unchanged_and_uncredited(self):
        inv=json.loads((context.O/'inventory-v7.json').read_bytes())
        self.assertEqual(len(inv['original_providers']),3)
        self.assertTrue(all(v['current_complete_ELF_slot_equals_original']for v in inv['original_providers'].values()))
        self.assertEqual([v['function']for v in inv['actual_direct_callers']],['func_15171BF4'])
        meta=json.loads((context.O/'providers-v16.json').read_bytes())
        self.assertTrue(all(v['current_complete_slot_retail_exact']for v in meta['captures'].values()))
        self.assertEqual(meta['selected_constructor'],'func_150BD954')
    def test_09_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
