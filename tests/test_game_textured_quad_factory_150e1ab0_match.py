"""Complete typed textured-quad constructor qualification."""
import subprocess,sys,unittest
from tools.experiments import game_textured_quad_factory_150e1ab0_match as context
class TexturedQuadFactoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_textured_quad_factory_150e1ab0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_comment_tokens_wrapper_compile_and7_caller_returns(self):self.role('interfaces')
    def test_02_SDK58_pins_and252_rejects(self):self.role('sdk')
    def test_03_guest1056_cases359_cuts16_literal_aliases(self):self.role('guest')
    def test_04_complete8_function_padders10_guards16_links(self):self.role('objects')
    def test_05_complete60_and59_word_callers(self):self.role('callers')
    def test_06_native640_cases_three_profiles_and12_controls(self):self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
