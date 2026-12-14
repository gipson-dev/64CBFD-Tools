"""Direct timed-billboard match and bounded original callback qualification."""
import json,unittest
from tools.experiments import game_timed_billboard_15149838_match as c
class TimedBillboardTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_natural_words_complete_owner_and_pool_context(self):
  r=self.receipt('qualification-v14');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guards']),(151,40,151,0));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution']);self.assertTrue(r['other35_raw_and_padded_functions_fixed']);self.assertTrue(r['old_pool_context_fail_closed'])
 def test_02_independent_guest_and_rounding(self):
  r=self.receipt('model-v15');self.assertEqual((r['cases'],r['runs'],r['reachable_words']),(1484,4452,147));self.assertTrue(r['all4_rounding_modes_and_sticky_flags'])
 def test_03_literal_faults_and_private_trap_choices(self):
  r=self.receipt('boundaries-v16');self.assertEqual((r['literal_access_cutsets'],r['cut_runs'],r['trap_runs'],r['effective_missing_BREAK_controls']),(185,555,144,48));self.assertTrue(r['hardware_divide_by_zero_result_not_claimed'])
 def test_04_original_callback_table_setter_and_predecessor(self):
  r=self.receipt('connected-v17');self.assertEqual((r['callback_cases'],r['callback_runs'],r['original_predecessor_transition_cases'],r['subsequent_root_runs']),(128,384,16,48));self.assertTrue(r['all16original_state_setter_words_visited'])
 def test_05_native_complete_actor_and_late_reads(self):
  r=self.receipt('native-v18');self.assertEqual((r['vectors'],r['native_positive_entries'],r['effective_control_runs']),(555,3330,30));self.assertTrue(r['complete_actor_initial_final_and_helper_snapshots'])
 def test_06_GNU_rebases_and_SDK_contracts(self):
  r=self.receipt('interfaces-v19b');self.assertEqual((r['GNU_links'],r['carry_layouts'],r['quiet_SDK_actual_root_and_setter_compiles'],r['hard_API_member_type_offset_rejections']),(12,4,2,78))
 def test_07_current_complete_linked_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_08_frozen_and_live_input_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
