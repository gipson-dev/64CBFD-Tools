"""Transformed quad source, scheduling, ABI and literal image gates."""
import json,unittest
from tools.experiments import game_transformed_quad_150cd59c_match as c
class TransformedQuadTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_owner_and_schedule_derivation(self):
  r=self.receipt('qualification-v12');self.assertEqual((r['raw_words'],r['frame'],r['direct_words'],r['new_guards']),(151,216,95,56));self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution'])
 def test_02_symbolic_complete_ABI_state(self):
  r=self.receipt('symbolic-v14');self.assertEqual((r['branch_combinations'],r['effective_controls']),(8,7));self.assertTrue(r['complete_final_GPR_FPR_FCSR_HILO_private_stack_public_memory_equal'])
 def test_03_independent_guest_and_access_boundaries(self):
  r=self.receipt('guest-v15');self.assertEqual((r['cases'],r['executions'],r['root_words_visited'],r['fault_prefixes']),(1884,5652,151,799))
 def test_04_effective_semantic_controls(self):self.assertEqual(self.receipt('controls-v16')['count'],7)
 def test_05_GNU_and_SDK_interfaces(self):
  r=self.receipt('interfaces-v17');self.assertEqual((r['GNU_links'],r['quiet_SDK_compilations'],r['ABI_offset_member_rejections']),(12,2,52))
 def test_06_native_C_banks_and_callback(self):
  r=self.receipt('native-v18');self.assertEqual((r['vectors'],r['positive_entries'],r['effective_C_controls']),(998,5988,21))
 def test_07_actual_dispatcher_window(self):
  r=self.receipt('caller-v19');self.assertEqual((r['cases'],r['executions'],r['actual_window_words'],r['target_slot']),(512,1536,26,17))
 def test_08_current_complete_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_09_live_and_frozen_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
