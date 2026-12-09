"""Spatial target query: typed records, complete caller/providers, guards and image."""
import subprocess,sys,unittest
from tools.experiments import game_spatial_target_1507ffd8_match as context
class SpatialTargetQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_spatial_target_1507ffd8_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-3500:])
    def test_01_closed_frame_and_instruction_relation(self):self.role('transfer')
    def test_02_guest_RAM_calls_and_access_cuts(self):self.role('guest')
    def test_03_SDK32_typed_native_and_controls(self):self.role('native')
    def test_04_complete_caller_and_boolean_continuation(self):self.role('callers')
    def test_05_complete_original_area_and_matrix_providers(self):self.role('connected')
    def test_06_guard_failure_controls_and_GNU_rebases(self):self.role('objects')
    def test_07_original_interfaces_and_object_extents(self):self.role('interfaces')
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
