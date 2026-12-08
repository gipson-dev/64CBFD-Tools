"""Radial-motion emitter: full semantic, ABI, guard and image qualification."""
import subprocess,sys,unittest
from tools.experiments import game_radial_motion_emitter_151bc370_match as context
class RadialMotionEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_radial_motion_emitter_151bc370_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-3000:])
    def test_01_original_interfaces(self):self.role('interfaces')
    def test_02_universal_schedule(self):self.role('static')
    def test_03_complete_guest_and_fault_prefixes(self):self.role('guest')
    def test_04_SDK32_native_and_effective_controls(self):self.role('native')
    def test_05_complete_original_parent(self):self.role('callers')
    def test_06_expected_word_guards_and_GNU_rebases(self):self.role('objects')
    def test_07_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
