"""Sequence-completion source, ABI, guest, native and whole-image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_sequence_completion_1501e81c_match as context
class SequenceCompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_sequence_completion_1501e81c_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_all26_paths18_controls_and53_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_actual_owner_SDK16_pins44_rejects(self):self.role('sdk')
    def test_03_both_whole_owner_padders56_neighbors16_links(self):self.role('objects')
    def test_04_guest1408_cases201_cuts_private_and_undefined_boundaries(self):self.role('guest')
    def test_05_three_real_callers864_cases12_annul_skips(self):self.role('callers')
    def test_06_native1408_vectors12672_calls16_C_controls(self):
        self.role('vectors');self.assertEqual(context.sha(context.O/'native-vectors-v18.inc'),context.MANIFEST['native_vectors_SHA256']);self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
