"""Attached owner effect, exact private frame and consistent actual-caller ABI."""
import json,unittest
from tools.experiments import game_attached_owner_effect_150f0bec_match as c
class AttachedOwnerEffectTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_complete_owner_and_cycle(self):
  r=self.receipt('qualification-v12');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guards']),(151,176,127,24));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution'])
 def test_02_independent_guest_and_literal_padding(self):
  r=self.receipt('guest-v13');self.assertEqual((r['cases'],r['executions'],r['root_words_visited']),(1052,3156,151));self.assertEqual((r['descriptor_initialized_bytes'],r['payload_initialized_bytes']),(109,17));self.assertTrue(r['all_full112_descriptor_and20_payload_bytes_observed'])
 def test_03_parametric_scratch_liveness(self):
  r=self.receipt('proof-v14');self.assertEqual((r['closed_scratch_registers'],r['effective_controls']),(10,7));self.assertTrue(r['no_unrelated_mapped_liveins']);self.assertTrue(r['no_mapped_liveouts'])
 def test_04_actual_caller_prototype_complete_owner(self):
  r=self.receipt('caller-v15');self.assertEqual((r['caller_words'],r['fresh_caller_IDOs'],r['caller_owner_functions']),(31,2,328));self.assertTrue(r['whole_padded_caller_owner_identical'])
 def test_05_GNU_and_SDK(self):
  r=self.receipt('interfaces-v16');self.assertEqual((r['GNU_links'],r['quiet_SDK_root_and_typed_caller_compiles'],r['ABI_size_offset_and_member_rejections']),(12,2,80))
 def test_06_effective_semantic_controls(self):self.assertEqual(self.receipt('controls-v17')['count'],7)
 def test_07_complete_connected_original_caller(self):
  r=self.receipt('connected-v18');self.assertEqual((r['cases'],r['executions'],r['actual_original_caller_words']),(512,1536,31));self.assertTrue(r['all_caller_words_visited'])
 def test_08_native_C_and_padding_transport(self):
  r=self.receipt('native-v19');self.assertEqual((r['vectors'],r['positive_entries'],r['effective_C_controls']),(412,2472,21));self.assertTrue(r['no_output_byte_exclusions']);self.assertTrue(r['all6_portable_padding_bytes_observed_and_transport_checked_not_assigned_expected_values'])
 def test_09_current_complete_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_10_frozen_and_live_inputs(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
