"""Complete signed-vertex plane solver recovery qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_plane_slope_solver_1510e388_match as context
class PlaneSlopeSolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_plane_slope_solver_1510e388_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_562_paths14_controls_and45_derived_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_SDK8_pins38_rejects_and5_actual_call_sites(self):self.role('sdk');self.role('inventory')
    def test_03_complete5_function_padders90_stale_words16_links(self):self.role('objects')
    def test_04_guest5768_cases405_cuts68_literal_aliases(self):self.role('guest')
    def test_05_complete43_word_caller_and4_actual_windows(self):self.role('callers')
    def test_06_native7332_cases3_profiles16_C_controls(self):self.role('vectors');self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
