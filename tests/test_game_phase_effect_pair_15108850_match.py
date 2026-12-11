"""Complete paired phase-effect constructor qualification."""
import subprocess,sys,unittest
from tools.experiments import game_phase_effect_pair_15108850_match as context
class PhaseEffectPairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_phase_effect_pair_15108850_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_actual_SDK47_pins_and118_rejects(self):self.role('sdk')
    def test_02_guest528_cases_and260_access_cuts(self):self.role('guest')
    def test_03_dual_padders17_guards_and16_links(self):self.role('objects')
    def test_04_native512_cases_three_profiles_and10_controls(self):self.role('native')
    def test_05_complete9_word_caller_and528_cases(self):self.role('callers')
    def test_06_complete82_function_caller_owner_fixed(self):self.role('caller_owner')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
