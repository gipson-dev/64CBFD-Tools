"""Animation-event walker: focused replay and sealed broad-build reuse."""
import json,subprocess,sys,unittest
from tools.experiments import game_animation_event_walker_1506ad30_match as context
class AnimationEventWalkerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_animation_event_walker_1506ad30_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-3000:])
    def test_01_original_interfaces_and_both_C_callers(self):self.role('interfaces');self.role('second_companion')
    def test_02_inductive_transfer_and_liveness_controls(self):self.role('static')
    def test_03_complete_guest_reference(self):self.role('guest')
    def test_04_SDK32_native_and_controls(self):self.role('native')
    def test_05_all_complete_original_callers(self):self.role('callers');self.role('caller_controls')
    def test_06_guard_relocations_and_access_boundaries(self):self.role('objects')
    def test_07_callback_ABI_controls_and_nonreturning_prefixes(self):self.role('boundaries')
    def test_08_complete_image_prediction_and_broad_receipt_reuse(self):context.verify_image_receipt()
if __name__=='__main__':unittest.main()
