"""Angular emitter: original callers, bounded providers, SDK32 and full image."""
import json,subprocess,sys,unittest
from tools.experiments import game_angular_request_emitter_15150178_match as context
class AngularRequestEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_angular_request_emitter_15150178_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-3000:]+q.stderr[-4000:])
    def test_01_fresh_complete_owner_frame_and_provider_relation(self):
        for name in('selection-v8','providers-v6','inventory-v5'):
            self.assertTrue(json.loads((context.O/(name+'.json')).read_bytes())['passed'])
    def test_02_guest_full_memory_calls_and_live_settings(self):self.role('guest')
    def test_03_effective_original_instruction_controls(self):self.role('controls')
    def test_04_actual_SDK32_layouts_caller_and_compiled_controls(self):self.role('native')
    def test_05_all7_complete_original_callers_and_boundary_controls(self):self.role('callers')
    def test_06_guard_failure_controls_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_07_fresh_full_caller_interfaces_and_unsigned_induction(self):
        for name in('interfaces-v15','loop-proof-v13'):
            self.assertTrue(json.loads((context.O/(name+'.json')).read_bytes())['passed'])
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
