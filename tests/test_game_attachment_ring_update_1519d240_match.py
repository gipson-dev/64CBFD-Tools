"""Ring integration, actual dispatcher lifetime and float-array copy allocation."""
import json,subprocess,sys,unittest
from tools.experiments import game_attachment_ring_update_1519d240_match as context
class AttachmentRingUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_attachment_ring_update_1519d240_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_whole_owner_both_padders_rebases_and_guard_rejections(self):
        self.assertTrue(json.loads((context.O/'objects-v11.json').read_bytes())['passed']);self.role('guards')
    def test_03_guest_ring_expiry_wrap_bitcopy_and_access_cuts(self):self.role('guest')
    def test_04_actual_dispatcher_registry_and_return_lifetime(self):self.role('caller')
    def test_05_defined_SDK32_five_TUs_three_profiles_and13_controls(self):self.role('native')
    def test_02_SDK_factory_float_array_and_registry_ABI(self):self.role('interfaces')
    def test_06_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
