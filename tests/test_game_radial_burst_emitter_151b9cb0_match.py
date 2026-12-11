"""Direct C match, typed ABI neighbor, full dispatcher and strict complete image."""
import json,subprocess,sys,unittest
from tools.experiments import game_radial_burst_emitter_151b9cb0_match as context
class RadialBurstEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_radial_burst_emitter_151b9cb0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_SDK28_pins_and80_incompatible_rejects(self):self.role('interfaces')
    def test_02_guest495_cases_and425_access_cuts(self):self.role('guest')
    def test_03_native480_cases_three_profiles_and8_wrong_bodies(self):self.role('native')
    def test_04_complete74_word_dispatcher186_connected_cases(self):self.role('callers')
    def test_05_both_full_owner_padders_and16_GNU_rebased_links(self):self.role('objects')
    def test_06_independent_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
