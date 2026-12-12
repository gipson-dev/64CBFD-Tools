"""Full double-bank quad renderer recovery qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_double_bank_quad_renderer_1510e120_match as context
class DoubleBankQuadRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_double_bank_quad_renderer_1510e120_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True);(context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr);self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-6000:])
    def test_01_whole_routine_all_path_proof_and15_controls(self):self.assertTrue(json.loads((context.O/'static-controls.json').read_bytes())['passed'])
    def test_02_SDK24_pins92_rejects_and_constructor_domain(self):self.role('sdk');self.role('inventory')
    def test_03_complete5_function_padders116_guards16_links(self):self.role('objects')
    def test_04_guest1960_cases390_cuts12_literal_aliases(self):self.role('guest')
    def test_05_complete348_word_parent47_word_range13_word_after(self):self.role('callers')
    def test_06_native1574_cases3_profiles15_C_controls(self):self.role('mmap');self.role('after');self.role('vectors');self.role('native')
    def test_07_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
