"""Crossing constructor packets, execution, caller ABI and complete image."""
import json,unittest
from tools.experiments import game_crossing_effect_150e5fd0_match as c
class CrossingEffectTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_complete_owner(self):
  r=self.receipt('qualification-v12');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guards']),(152,240,144,8));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution'])
 def test_02_closed_register_cycle(self):
  r=self.receipt('proof-v14');self.assertEqual(r['effective_controls'],8);self.assertTrue(r['all_mapped_values_dead_before_first_call'])
 def test_03_guest_and_fault_prefixes(self):
  r=self.receipt('guest-v13');self.assertEqual((r['cases'],r['executions'],r['root_words_visited'],r['access_cuts']),(1375,4125,151,374));self.assertEqual((r['descriptor_initialized_bytes'],r['no_trace_payload_initialized_bytes']),(67,2));self.assertTrue(r['original_padded_complete_literal_private_and_fault_states_equal'])
 def test_04_actual_caller_argument_window(self):
  r=self.receipt('caller-v15');self.assertEqual((r['cases'],r['executions'],r['connected_argument_window_words']),(256,768,42));self.assertTrue(r['all11_arguments_and_delay_slot_checked'])
 def test_05_GNU_and_SDK(self):
  r=self.receipt('interfaces-v16');self.assertEqual((r['GNU_links'],r['quiet_SDK_typed_caller_compiles'],r['ABI_size_offset_rejections']),(15,2,82))
 def test_06_semantic_controls(self):self.assertEqual(self.receipt('controls-v17')['count'],8)
 def test_07_native_and_retained_transport(self):
  r=self.receipt('native-v19');self.assertEqual((r['vectors'],r['positive_entries'],r['effective_C_controls']),(356,2136,24));self.assertTrue(r['no_output_byte_exclusions']);self.assertTrue(r['all_retained_packet_bytes_provider_observed_and_full_transport_checked'])
 def test_08_current_complete_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_09_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
