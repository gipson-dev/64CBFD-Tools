"""Cumulative key-path lengths: source, ABI, original calls and strict image."""
import json,subprocess,sys,unittest
from tools.experiments import game_path_lengths_15020388_match as context
class PathLengthsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_path_lengths_15020388_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-6500:])
    def test_01_source_closed_roles_FP_and164_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_actual_owner_SDK13_pins32_rejects(self):self.role('sdk')
    def test_03_two_whole_owner_padders56_neighbors16_links(self):self.role('objects')
    def test_04_guest69_cases1569_cuts376_private_aliases(self):self.role('guest')
    def test_05_original_controller108_cases324_runs(self):self.role('callers')
    def test_06_native160_vectors1440_calls8_controls(self):
        self.role('native');self.assertEqual(context.sha(context.O/'native-vectors-v33.inc'),context.MANIFEST['native_vectors_SHA256'])
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
