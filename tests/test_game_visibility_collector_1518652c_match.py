"""Qualified visibility collector; bounded C evidence and literal padded evidence."""
import subprocess,sys,unittest
from tools.experiments import game_visibility_collector_1518652c_match as context
class VisibilityCollectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_visibility_collector_1518652c_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_static_CFG_proof_and5_effective_controls(self):
        self.assertTrue((context.O/'allocation-proof-v26.json').is_file());self.assertTrue((context.O/'proof-controls-v27.json').is_file())
    def test_02_SDK22_pins_and92_rejects(self):self.role('sdk')
    def test_03_complete32_function_padders110_guards16_links(self):self.role('objects')
    def test_04_guest1280_cases437_cuts12_literal_aliases(self):self.role('guest')
    def test_05_connected42_word_caller_window256_cases(self):self.role('callers')
    def test_06_native512_cases_three_profiles_and12_controls(self):self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
