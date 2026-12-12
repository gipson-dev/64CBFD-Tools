"""Segment coefficients and distance samples: source, ABI, original calls and strict image."""
import json,subprocess,sys,unittest
from tools.experiments import game_segment_cache_15020878_match as context
class SegmentCacheTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_segment_cache_15020878_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-6500:])
    def test_01_source_closed_roles_FP_and335_guards(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_actual_owner_SDK15_pins36_rejects(self):self.role('sdk')
    def test_03_two_whole_owner_padders56_neighbors16_links(self):self.role('objects')
    def test_04_guest93_cases2736_cuts468_private_aliases(self):self.role('guest')
    def test_05_original_cache_gate92_cases276_runs(self):self.role('callers')
    def test_06_native152_vectors1368_calls8_controls(self):
        self.role('native');self.assertEqual(context.sha(context.O/'native-vectors-v30.inc'),context.MANIFEST['native_vectors_SHA256'])
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
