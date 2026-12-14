"""Actor water/script flags, legacy callback word, execution and complete image."""
import json,unittest
from tools.experiments import game_actor_water_script_flags_15103430_match as c
class ActorWaterScriptFlagsTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_complete_owner_and_slot(self):
  r=self.receipt('qualification-v12');self.assertEqual((r['raw_words'],r['slot_words'],r['frame'],r['direct_words'],r['new_guards']),(149,152,40,147,2));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution'])
 def test_02_branch_commutation(self):
  r=self.receipt('proof-v14');self.assertEqual(r['effective_controls'],6);self.assertTrue(r['all_memory_register_FP_stack_and_ABI_effects_identical'])
 def test_03_guest_and_fault_prefixes(self):
  r=self.receipt('guest-v13');self.assertEqual((r['cases'],r['executions'],r['root_words_visited'],r['access_cuts']),(1612,4836,130,182));self.assertEqual(len(r['statically_exact_unreachable_words']),19);self.assertTrue(r['all_register_private_stack_access_call_and_fault_states_equal'])
 def test_04_complete_actual_dispatcher(self):
  r=self.receipt('caller-v15');self.assertEqual((r['cases'],r['executions'],r['actual_original_dispatcher_words']),(256,768,17));self.assertTrue(r['all17_words_visited']);self.assertTrue(r['original_slot15_table_entry_loaded'])
 def test_05_GNU_SDK_and_existing_helper(self):
  r=self.receipt('interfaces-v16');self.assertEqual((r['GNU_links'],r['quiet_SDK_typed_caller_compiles'],r['ABI_size_offset_rejections']),(15,2,34));self.assertTrue(r['existing_no_prototype_callback_type_compatible_with_word_signature'])
 def test_06_effective_controls(self):self.assertEqual(self.receipt('controls-v17')['count'],7)
 def test_07_native_actual_variadic_C_and_dispatcher(self):
  r=self.receipt('native-v19');self.assertEqual((r['vectors'],r['positive_entries'],r['effective_C_controls']),(100,600,24));self.assertTrue(r['no_output_byte_exclusions']);self.assertTrue(r['actual_C_variadic_helper_and_dispatcher_bodies_unchanged'])
 def test_08_current_complete_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_09_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
