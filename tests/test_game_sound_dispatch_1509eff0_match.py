"""Natural script-sound dispatcher and promoted/narrow ABI qualification."""
import json,unittest
from tools.experiments import game_sound_dispatch_1509eff0_match as c
class SoundDispatchTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_natural_words_table_and_complete_owner(self):
  r=self.receipt('qualification-v10');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guard_rows']),(150,48,150,0));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution']);self.assertEqual((r['other_raw_functions_fixed'],r['other_padded_functions_fixed']),(16,16))
 def test_02_independent_guest_and_fault_prefixes(self):
  r=self.receipt('model-v11');self.assertEqual((r['cases'],r['runs'],r['reachable_words'],r['access_cutsets']),(2699,8097,149,259));self.assertEqual(r['unreachable_retained_word'],88)
 def test_03_native_and_actual_handle_wrappers(self):
  r=self.receipt('native-v12c');self.assertEqual((r['vectors'],r['native_positive_entries'],r['effective_control_runs']),(2692,16152,24));self.assertTrue(r['actual_two_handle_wrappers_executed'])
 def test_04_original_VM_and_wrapper_chains(self):
  r=self.receipt('connected-v13');self.assertEqual((r['caller_cases'],r['caller_runs'],r['wrapper_cases'],r['wrapper_runs']),(192,576,112,336));self.assertEqual(r['original_wrapper_words_visited'],{'func_1509F5A8':19,'func_1509F6B0':14,'func_10010F30':22})
 def test_05_GNU_rebases_and_named_parameter_types(self):
  r=self.receipt('interfaces-v14b');self.assertEqual((r['GNU_links'],r['GNU_layouts'],r['SDK32_quiet_positive_compiles'],r['hard_parameter_and_root_contract_rejections']),(12,4,2,76))
 def test_06_current_complete_linked_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_07_frozen_and_live_input_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
