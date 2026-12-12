"""Sequence-camera/actor-reset source, ABI, guest, native and whole-image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_sequence_actor_reset_1501ea18_match as context
class SequenceActorResetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_sequence_actor_reset_1501ea18_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_independent_pair_proof5_controls_and2_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_actual_owner_SDK30_pins68_rejects(self):self.role('sdk')
    def test_03_both_whole_owner_padders56_neighbors16_links(self):self.role('objects')
    def test_04_guest608_cases469_cuts60_private_aliases(self):self.role('guest')
    def test_05_real_caller192_and_connected_queue256_cases(self):self.role('callers')
    def test_06_native608_vectors5472_calls15_C_controls(self):
        self.role('vectors');self.assertEqual(context.sha(context.O/'native-vectors-v23.inc'),context.MANIFEST['native_vectors_SHA256']);self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
