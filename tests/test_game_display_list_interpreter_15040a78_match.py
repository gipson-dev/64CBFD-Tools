"""Whole interpreter body, checked switch, guest/native ABI and complete image."""
import json,unittest
from tools.experiments import game_display_list_interpreter_15040a78_match as c
class InterpreterTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_complete_semantic_frame_extent_and_guards(self):
  r=self.receipt('qualification-v12');self.assertEqual((r['raw_words'],r['frame'],r['provisional_direct_words'],r['guard_rows']),(148,184,54,96));self.assertTrue(r['both_padders_whole_original_substitution_equal'])
 def test_02_original_and_raw_complete_guest(self):
  r=self.receipt('model-v11');self.assertEqual((r['cases'],r['runs'],r['reachable_words'],r['maximum_nested_depth']),(1188,2376,148,20))
 def test_03_GNU_carries_all_guards_and_literal_faults(self):
  r=self.receipt('links-v15b');self.assertEqual((r['GNU_rebased_links'],len(r['effective_stale_guards']),len(r['unfitted_addend_carry_witnesses'])),(24,192,2));self.assertGreater(r['original_fitted_literal_access_cut_pairs'],0)
 def test_04_native_cross_TU_mutating_distinct_handlers(self):
  r=self.receipt('native-v13');self.assertEqual((r['vectors'],r['entry_calls'],len(r['effective_source_controls'])),(1192,7152,7));self.assertTrue(r['distinct256_native_handlers'])
 def test_05_fail_closed_switch_and_SDK32_types(self):
  r=self.receipt('contracts-v16');self.assertEqual((len(r['effective_pool_controls']),len(r['recovered_function_quiet_compiles']),len(r['effective_wrong_layout_or_API_rejects'])),(7,2,12))
 def test_06_complete_current_image(self):self.assertTrue(c.verify_image()['passed'])
if __name__=='__main__':unittest.main()
