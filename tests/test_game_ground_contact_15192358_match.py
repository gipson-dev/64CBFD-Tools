"""Ground contact: source/ABI, full caller, helpers, guards and complete image."""
import subprocess,sys,unittest
from tools.experiments import game_ground_contact_15192358_match as context
class GroundContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_ground_contact_15192358_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-3500:])
    def test_01_original_interfaces(self):self.role('interfaces')
    def test_02_closed_frame_and_instruction_relation(self):self.role('transfer')
    def test_03_guest_RAM_calls_and_access_cuts(self):self.role('guest')
    def test_04_SDK32_typed_native_and_controls(self):self.role('native')
    def test_05_complete_caller_and_registered_dispatch(self):self.role('callers')
    def test_06_original_RNG_and_direction_helpers(self):self.role('connected')
    def test_07_guard_failure_controls_and_GNU_rebases(self):self.role('objects')
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
