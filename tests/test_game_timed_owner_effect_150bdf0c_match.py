"""Actual RNG, original timer callback, SDK32 C and complete image qualification."""
import json,subprocess,sys,unittest
from tools.experiments import game_timed_owner_effect_150bdf0c_match as context
class TimedOwnerEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_timed_owner_effect_150bdf0c_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-4000:])
    def test_01_both_profiles_symbolic_context_and_complete_sections(self):
        for n in('selection-v11','symbolic-v9','sections-v10'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest145_words_and_actual64bit_RNG(self):self.role('guest')
    def test_03_complete45_word_timer_parent(self):self.role('callback')
    def test_04_SDK32_actual_factory_and_parent_O0_O2_O3(self):self.role('native')
    def test_05_fired_signedness_boundary_witnesses(self):self.role('supplement')
    def test_06_fourteen_effective_C_semantic_negatives(self):self.role('controls')
    def test_07_canonical_callback_types_and_dead_GP_scratch(self):self.role('abi')
    def test_08_all_guard_failures_GNU_rebases_and_access_cuts(self):self.role('objects')
    def test_09_unchanged_providers_and_callback_registration(self):
        inv=json.loads((context.O/'inventory-v3.json').read_bytes());self.assertEqual(len(inv['original_providers']),4)
        self.assertFalse(inv['actual_direct_callers']);self.assertEqual(inv['exact_word_pointer_literals'],['0x22f0e4'])
        self.assertTrue(json.loads((context.O/'interfaces-v12.json').read_bytes())['constructor_registers_callback79_and8_byte_owner_payload'])
    def test_10_independent_whole_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
