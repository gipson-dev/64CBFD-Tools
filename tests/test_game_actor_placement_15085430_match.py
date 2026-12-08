"""Actor placement: source/ABI, execution, guards and strict image reuse."""
import json,os,subprocess,sys,unittest
from tools.experiments import game_actor_placement_15085430_match as context
class ActorPlacementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def run_role(self,role):
        command=[sys.executable,'-B','-m','tools.tests.game_actor_placement_15085430_match_'+role]
        q=subprocess.run(command,cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+role+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-2500:])
    def test_01_qualified_source_and_ABI(self):
        self.assertTrue(json.loads((context.O/'interfaces-v4.json').read_bytes())['passed'])
    def test_02_symbolic_transfer_and_generated_padder(self):
        self.run_role('static');self.run_role('selection')
    def test_03_connected_guest(self):self.run_role('guest')
    def test_04_SDK32_native_and_controls(self):self.run_role('native')
    def test_05_all_original_callers(self):self.run_role('callers')
    def test_06_guards_rebases_and_access_prefixes(self):self.run_role('objects')
    def test_07_complete_image_prediction_and_explicit_reuse(self):context.verify_image_receipt()
if __name__=='__main__':unittest.main()
