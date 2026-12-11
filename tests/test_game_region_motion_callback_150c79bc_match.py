"""Full callback, actual dispatcher, SDK32 and independent image gates."""
import json,subprocess,sys,unittest
from tools.experiments import game_region_motion_callback_150c79bc_match as context
class RegionMotionCallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_region_motion_callback_150c79bc_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_closed_roles_and_both_complete_padders(self):self.assertTrue(json.loads((context.O/'objects-v26.json').read_bytes())['passed'])
    def test_02_all60_symbolic_paths_and16_instruction_controls(self):self.assertTrue(json.loads((context.O/'symbolic-v25.json').read_bytes())['passed'])
    def test_03_real_SDK14_pins_and52_incompatible_rejects(self):self.role('interfaces')
    def test_04_guest730_cases177_reached_words_and83_cuts(self):self.role('guest')
    def test_05_complete43word_dispatcher1460_connected_cases(self):self.role('callers')
    def test_06_native703_cases_three_profiles_and9_wrong_bodies(self):self.role('native')
    def test_07_independent_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
