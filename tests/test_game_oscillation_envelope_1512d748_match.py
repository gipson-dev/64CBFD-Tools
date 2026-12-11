"""Complete envelope, real SDK, connected wrappers and strict-image checks."""
import json,subprocess,sys,unittest
from tools.experiments import game_oscillation_envelope_1512d748_match as context
class OscillationEnvelopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_oscillation_envelope_1512d748_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_both_padders_closed_FP_block_rebases_and50_guard_rejects(self):self.assertTrue(json.loads((context.O/'objects-v57.json').read_bytes())['passed'])
    def test_02_actual_SDK_types_layout_and24_rejects(self):self.role('interfaces')
    def test_03_guest_all_unsigned_bytes_and_initialized_local(self):self.role('guest')
    def test_04_complete_literal_wrappers_and_argument_widths(self):self.role('caller')
    def test_05_native32_three_profiles_nine_defined_controls(self):self.role('native')
    def test_06_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
