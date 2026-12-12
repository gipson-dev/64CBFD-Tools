"""Complete guarded script-query recovery qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_script_query_1509e3dc_match as context
class ScriptQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_script_query_1509e3dc_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_closed_schedule_allocation_table_and5_controls(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_SDK20_pins120_rejects_and_actual_actor_extent(self):self.role('sdk');self.role('extent')
    def test_03_complete4_function_padders32_guards16_links(self):self.role('objects')
    def test_04_guest2264_cases63_cuts12_literal_aliases(self):self.role('guest')
    def test_05_complete92_word_indirect_caller1456_cases(self):self.role('inventory');self.role('callers')
    def test_06_native2664_cases3_profiles16_C_controls(self):self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
