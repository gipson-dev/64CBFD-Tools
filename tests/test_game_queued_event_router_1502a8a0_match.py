"""Natural event router, genuine original callers/lookups and SDK/native proof."""
import json,unittest
from tools.experiments import game_queued_event_router_1502a8a0_match as c
class EventRouterTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_natural_body_both_profiles_and_owner_padders(self):
  r=self.receipt('qualification-v9');self.assertEqual((r['raw_words'],r['alignment_words'],r['frame'],r['direct_words'],r['guard_rows']),(147,1,72,147,0));self.assertTrue(r['both_padders_whole_original_substitution_equal']);self.assertTrue(r['original_82_jlabel_exports_and_attributes_preserved_in_actual_generated_route'])
 def test_02_independent_guest_and_mutating_handler_contracts(self):
  r=self.receipt('model-v10');self.assertEqual((r['cases'],r['runs'],r['reachable_words'],r['unexecuted_indices']),(5741,17223,146,[33]))
 def test_03_original_leaf_pins_and_unreachable_instruction(self):
  r=self.receipt('interface-v11');self.assertEqual((r['unreachable_word'],r['branch_target_word']),(33,44));self.assertEqual([h['words']for h in r['helpers'].values()],[72,28])
 def test_04_complete_original_lookups_and_queue_caller(self):
  r=self.receipt('connected-v12b');self.assertEqual((r['root_cases'],r['root_runs'],r['parent_cases'],r['parent_runs']),(480,1440,240,720));self.assertTrue(r['live_queue_global_between_records_verified']);self.assertTrue(all(r['canonical_current_lookup_complete_bodies_exact'].values()))
 def test_05_SDK32_native_three_profiles_and_controls(self):
  r=self.receipt('native-v13c');self.assertEqual((r['vectors'],r['total_native_entry_calls'],len(r['effective_source_controls'])),(1989,11934,10));self.assertTrue(r['embedded_vectors_section_restored_and_every_entry_executable']);self.assertFalse(r['private_vector_bytes_reused_under_exact_hash'])
 def test_06_GNU_binding_carries_and_literal_faults(self):
  r=self.receipt('links-v14');self.assertEqual((r['GNU_links'],r['raw_original_fitted_literal_access_cut_sets'],r['fault_runs']),(20,198,594))
 def test_07_actual_SDK_function_types_and_layouts(self):
  r=self.receipt('contracts-v15');self.assertEqual((len(r['recovered_function_quiet_compiles']),len(r['effective_wrong_layout_or_API_rejects'])),(4,34))
 def test_08_complete_current_linked_image(self):self.assertTrue(c.verify_image()['passed'])
if __name__=='__main__':unittest.main()
