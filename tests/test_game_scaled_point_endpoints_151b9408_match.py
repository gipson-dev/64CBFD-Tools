"""Complete scaled point/endpoints callback and strict image qualification."""
import subprocess,sys,unittest
from tools.experiments import game_scaled_point_endpoints_151b9408_match as context
class ScaledPointEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_scaled_point_endpoints_151b9408_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_actual_dispatcher_SDK41_pins_and102_rejects(self):self.role('sdk')
    def test_02_guest592_cases_and190_full_access_cuts(self):self.role('guest')
    def test_03_native592_cases_three_profiles_and10_controls(self):self.role('native')
    def test_04_dual_complete_padders17_guards_and16_links(self):self.role('objects')
    def test_05_complete41_word_caller_and40_word_point_provider(self):self.role('callers')
    def test_06_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
