"""Semantic C and checked normalization of the complete sprite callback."""
import json,subprocess,sys,unittest
from tools.experiments import game_radial_sprite_update_151b9964_match as context
class RadialSpriteUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_radial_sprite_update_151b9964_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_actual_SDK41_pins_and100_incompatible_rejects(self):self.role('interfaces')
    def test_02_native1361_cases_three_profiles_and10_effective_controls(self):self.role('native')
    def test_03_both_padders53_guards_and16_rebased_links(self):self.role('objects')
    def test_04_guest1361_cases_and92_full_access_cuts(self):self.role('guest')
    def test_05_complete195_word_caller108_cases(self):self.role('callers')
    def test_06_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
