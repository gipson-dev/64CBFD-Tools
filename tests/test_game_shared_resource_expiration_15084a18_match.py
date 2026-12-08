"""Resource expiration: complete C, saved roles, caller and closed linked-image proof."""
import subprocess,sys,unittest
from tools.experiments import game_shared_resource_expiration_15084a18_match as context
class SharedResourceExpirationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_shared_resource_expiration_15084a18_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-3500:])
    def test_01_original_interfaces(self):self.role('interfaces')
    def test_02_void_companion_complete_owner(self):self.role('companion')
    def test_03_symbolic_blocks_and_frame_controls(self):self.role('transfer')
    def test_04_guest_public_RAM_and_access_cuts(self):self.role('guest')
    def test_05_SDK32_typed_native_and_controls(self):self.role('native')
    def test_06_complete_original_frame_driver(self):self.role('callers')
    def test_07_guard_insert_omit_and_GNU_rebases(self):self.role('objects')
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
