"""SDK bounds, typed providers, callback dispatcher, native32 and exact image."""
import json,subprocess,sys,unittest
from tools.experiments import game_framebuffer_bounds_150ce200_match as context
class FramebufferBoundsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_framebuffer_bounds_150ce200_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_both_padders_closed_blocks_rebases_and_word_rejects(self):self.assertTrue(json.loads((context.O/'objects-v20.json').read_bytes())['passed'])
    def test_02_actual_SDK_types_layout_and36_rejects(self):self.role('interfaces')
    def test_03_guest_complete_memory_and_access_cuts(self):self.role('guest')
    def test_04_complete_actual41word_dispatcher(self):self.role('caller')
    def test_05_native32_three_profiles_nine_defined_controls(self):self.role('native')
    def test_06_relocation_and_pool_ownership_rejects(self):self.role('controls')
    def test_07_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
