"""Complete radial burst, caller ABI, original data and image qualification."""
import json,unittest
from tools.experiments import game_radial_burst_1514ab5c_match as c
class RadialBurstTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_frame_extent_and_five_schedule_words(self):
  r=self.receipt('qualification-v11');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['guard_rows']),(144,208,139,5));self.assertTrue(r['both_padders_original_substitution_equal'])
 def test_02_full_guest_and_descriptor_reuse(self):
  r=self.receipt('model-v12');self.assertEqual((r['cases'],r['runs'],r['unexecuted_indices']),(2192,4384,[114]))
 def test_03_GNU_carries_guards_faults_and_break7(self):
  r=self.receipt('links-v13b');self.assertEqual((r['GNU_rebased_links'],len(r['effective_stale_guards']),r['explicit_original_break7_runs']),(20,10,12));self.assertEqual(r['original_fitted_literal_access_cut_pairs'],192)
 def test_04_native_cross_TU_and_semantic_controls(self):
  r=self.receipt('native-v14');self.assertEqual((r['vectors'],r['total_calls'],len(r['effective_source_controls'])),(436,2616,8))
 def test_05_original_complete_caller(self):
  r=self.receipt('caller-v15');self.assertEqual((r['cases'],r['runs'],r['original_parent_words']),(64,192,117))
 def test_06_pool_fail_closed_and_actual_SDK_types(self):
  r=self.receipt('contracts-v19b');self.assertEqual((len(r['effective_pool_controls']),len(r['recovered_function_quiet_compiles']),len(r['effective_wrong_layout_or_API_rejects'])),(6,4,16))
 def test_07_complete_current_image(self):self.assertTrue(c.verify_image()['passed'])
if __name__=='__main__':unittest.main()
