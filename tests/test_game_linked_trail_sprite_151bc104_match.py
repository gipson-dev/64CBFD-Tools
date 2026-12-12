"""Complete linked position/trail/sprite constructor qualification."""
import subprocess,sys,unittest
from tools.experiments import game_linked_trail_sprite_151bc104_match as context
class LinkedTrailSpriteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_linked_trail_sprite_151bc104_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_complete16_function_caller_owner_and_void_API(self):self.role('caller_owner')
    def test_02_SDK53_pins_and134_rejects(self):self.role('sdk')
    def test_03_guest1056_cases318_cuts20_literal_aliases(self):self.role('guest')
    def test_04_dual_complete_padders52_guards_and16_links(self):self.role('objects')
    def test_05_complete10_word_callback_and38_word_dispatcher(self):self.role('callers')
    def test_06_native1024_cases_three_profiles_and11_controls(self):self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
