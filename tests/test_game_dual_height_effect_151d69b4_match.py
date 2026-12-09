"""Two effect configurations, real height record and complete original caller."""
import json,subprocess,sys,unittest
from tools.experiments import game_dual_height_effect_151d69b4_match as context
class DualHeightEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_dual_height_effect_151d69b4_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_fresh_owner_frame_and_height_relation(self):
        for n in('selection-v9','shape-v7','inventory-v3'):
            self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_reference_records_and_literal_providers(self):self.role('guest')
    def test_03_SDK32_separate_caller_and_real_height_C(self):self.role('native')
    def test_04_normally_completed_semantic_controls(self):self.role('controls')
    def test_05_complete276_word_original_caller(self):self.role('callers')
    def test_06_guard_failures_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_07_recovered_API_and_live_caller_boundary(self):
        self.assertTrue(json.loads((context.O/'interfaces-v8.json').read_bytes())['passed'])
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
