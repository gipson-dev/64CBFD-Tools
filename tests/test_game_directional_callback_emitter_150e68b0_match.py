"""Complete SDK32 directional emitter and linked image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_directional_callback_emitter_150e68b0_match as context
class DirectionalCallbackEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_directional_callback_emitter_150e68b0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_both_complete_padders_and_symmetric_comparison_proof(self):self.assertTrue(json.loads((context.O/'objects-v17.json').read_bytes())['passed'])
    def test_02_actual_callback_tables_and_whole_unchanged_caller(self):self.assertTrue(json.loads((context.O/'inventory-v18.json').read_bytes())['passed'])
    def test_03_SDK38_pins_and40_incompatible_ABI_rejects(self):self.role('interfaces')
    def test_04_all181_words_guest1224_cases_and253_cuts(self):self.role('guest')
    def test_05_complete110word_caller2016_connected_cases(self):self.role('callers')
    def test_06_native967_cases_all_three_profiles17_wrong_bodies(self):self.role('native')
    def test_07_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
