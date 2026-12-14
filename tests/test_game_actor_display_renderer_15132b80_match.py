"""Actor display renderer, callback repairs and complete-image qualification."""
import json,unittest
from tools.experiments import game_actor_display_renderer_15132b80_match as c
class ActorDisplayTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_complete_owner_and_closed_allocation(self):
  r=self.receipt('qualification-v17');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guards']),(151,112,82,69));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution']);self.assertTrue(r['other30_raw_and_padded_functions_fixed'])
 def test_02_independent_guest_and_literal_boundaries(self):
  r=self.receipt('model-v18');self.assertEqual((r['cases'],r['runs'],r['access_cutsets'],r['access_cut_runs']),(1288,3864,132,396));self.assertTrue(r['all151_words_visited'])
 def test_03_effective_semantic_controls(self):
  r=self.receipt('controls-v19');self.assertEqual((r['semantic_controls'],r['effective_failures']),(7,18))
 def test_04_GNU_and_actual_SDK_interfaces(self):
  r=self.receipt('interfaces-v20');self.assertEqual((r['GNU_links'],r['carry_layouts'],r['quiet_SDK_root_all3callbacks_and_all3providers_compiles'],r['hard_API_member_and_offset_rejections']),(12,4,2,80))
 def test_05_native_actor_output_and_helper_snapshots(self):
  r=self.receipt('native-v21');self.assertEqual((r['vectors'],r['native_positive_entries'],r['effective_control_runs']),(1284,7704,24));self.assertTrue(r['pointer_representations_explicitly_rebased_not_excluded'])
 def test_06_actual_dispatcher_windows_and_void_pointer_API(self):
  r=self.receipt('connected-v23');self.assertEqual((r['caller_cases'],r['caller_runs'],r['caller_controls']),(1152,3456,4));self.assertTrue(r['both_real_draw_JALR_sites'])
 def test_07_actual_original_and_native_callback_returns(self):
  r=self.receipt('callbacks-v24');self.assertEqual((r['original_callback_cases'],r['original_raw_padded_callback_runs'],r['native_positive_entries'],r['effective_control_runs']),(768,2304,4608,18));self.assertTrue(r['actual_three_repaired_C_bodies_executed'])
 def test_08_current_complete_linked_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_09_frozen_and_live_input_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
