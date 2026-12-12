"""Sequence sample-provider source, ABI, guest, native and complete-image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_sequence_samples_1501f72c_match as context
class SequenceSampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_sequence_samples_1501f72c_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_literal_prefix_ordered_suffix17_controls24_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_actual_owner_SDK18_pins48_rejects(self):self.role('sdk')
    def test_03_both_whole_owner_padders56_neighbors16_links(self):self.role('objects')
    def test_04_guest840_cases577_cuts_private_and_undefined_boundaries(self):self.role('guest')
    def test_05_two_real_caller_legs288_cases864_runs(self):self.role('callers')
    def test_06_native284_vectors2556_calls14_C_controls(self):
        self.role('vectors');self.assertEqual(context.sha(context.O/'native-vectors-v22.inc'),context.MANIFEST['native_vectors_SHA256']);self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
