"""Ground-rebound callback: semantics, both complete callers and exact linked image."""
import subprocess,sys,unittest
from tools.experiments import game_ground_rebound_effect_151389a8_match as context
class GroundReboundEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_ground_rebound_effect_151389a8_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-3500:])
    def test_01_original_interfaces_and_registry(self):self.role('interfaces')
    def test_02_universal_mode_and_float_transfer(self):self.role('transfer')
    def test_03_complete_guest_and_fault_prefixes(self):self.role('guest')
    def test_04_SDK32_native_and_controls(self):self.role('native')
    def test_05_both_complete_original_callers(self):self.role('callers')
    def test_06_caller_result_and_live_frame_controls(self):self.role('caller_controls')
    def test_07_expected_word_guards_and_GNU_rebases(self):self.role('objects')
    def test_08_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
