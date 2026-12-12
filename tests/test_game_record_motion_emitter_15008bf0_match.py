"""Complete record-motion emitter recovery qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_record_motion_emitter_15008bf0_match as context
class RecordMotionEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_record_motion_emitter_15008bf0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_proof15_controls_and101_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_SDK27_pins64_rejects_and_complete_caller_inventory(self):self.role('sdk');self.role('inventory')
    def test_03_both_complete_padders202_stale_words16_links(self):self.role('objects')
    def test_04_guest2624_cases141_cuts90_literal_aliases(self):self.role('guest')
    def test_05_complete16_word_dispatcher1152_cases(self):self.role('callers')
    def test_06_native2176_vectors3_profiles17_C_controls(self):self.role('vectors');self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
