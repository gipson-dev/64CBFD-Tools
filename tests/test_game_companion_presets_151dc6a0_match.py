"""Companion presets: typed interfaces, full caller, schedule and complete image."""
import json,subprocess,sys,unittest
from tools.experiments import game_companion_presets_151dc6a0_match as context
class CompanionPresetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_companion_presets_151dc6a0_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2500:]+q.stderr[-3500:])
    def test_01_fresh_complete_dependency_and_schedule_relation(self):
        self.assertTrue(json.loads((context.O/'dependency-proof-v7.json').read_bytes())['passed'])
        self.assertTrue(json.loads((context.O/'normalization-v9.json').read_bytes())['passed'])
    def test_02_guest_full_memory_calls_and_descriptor(self):self.role('guest')
    def test_03_effective_original_semantic_controls(self):self.role('controls')
    def test_04_actual_SDK32_types_typed_caller_and_controls(self):self.role('native')
    def test_05_complete_original_caller_and_parent_payload(self):self.role('callers')
    def test_06_guard_failure_controls_and_GNU_rebases(self):self.role('objects')
    def test_07_actual_provider_widths_and_source_interfaces(self):self.role('interfaces')
    def test_08_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
