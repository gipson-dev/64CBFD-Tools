"""Natural extended point-effect configuration and original-call ABI qualification."""
import json,unittest
from tools.experiments import game_extended_point_effect_1513a24c_match as c
class PointEffectTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_natural_root_and_complete_actual_owner(self):
  r=self.receipt('qualification-v19');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guard_rows']),(144,176,144,0));self.assertTrue(r['actual_C_padder_whole_owner_equals_original_substitution']);self.assertEqual((r['other_raw_functions_fixed'],r['other_padded_functions_fixed']),(63,64))
 def test_02_independent_guest_every_instruction(self):
  r=self.receipt('model-v20');self.assertEqual((r['cases'],r['runs'],r['reachable_words']),(1264,3792,144));self.assertEqual(r['unexecuted_indices'],[])
 def test_03_native_SDK32_and_defined_object_bytes(self):
  r=self.receipt('native-v21b');self.assertEqual((r['vectors'],r['total_native_entry_calls'],len(r['effective_source_controls'])),(1264,7584,10));self.assertTrue(r['native_uninitialized_padding_or_optional_bytes_not_read'])
 def test_04_actual_definition_API_and_layouts(self):
  r=self.receipt('contracts-v22');self.assertEqual((len(r['quiet_definition_compiles']),len(r['hard_API_or_layout_rejects'])),(4,76))
 def test_05_GNU_low_halves_and_literal_fault_boundaries(self):
  r=self.receipt('links-v23b');self.assertEqual((r['GNU_links'],r['GNU_layouts'],r['literal_access_cut_sets'],r['fault_runs']),(16,4,858,2574))
 def test_06_original_provider_command_and_caller_windows(self):
  r=self.receipt('connected-v24e');self.assertEqual((r['connected_provider_cases'],r['connected_provider_runs'],r['caller_window_cases'],r['caller_window_runs'],r['actual_root_entries']),(160,480,160,480,120));self.assertEqual((r['original_provider_words_visited'],r['original_command_words_visited']),(313,18));self.assertTrue(r['complete_caller_bodies_frozen_but_only_named_setup_windows_executed'])
 def test_07_current_complete_linked_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_08_frozen_and_live_input_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
