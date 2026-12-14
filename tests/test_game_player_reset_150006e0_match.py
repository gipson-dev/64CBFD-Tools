"""Player reset source, ABI, array alias, execution and whole image gates."""
import json,unittest
from tools.experiments import game_player_reset_150006e0_match as c
class PlayerResetTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.prepare_run()
 def receipt(self,n):
  r=json.loads((c.O/(n+'.json')).read_bytes());self.assertTrue(r['passed']);return r
 def test_01_owner_and_array_alias_guards(self):
  r=self.receipt('qualification-v13');self.assertEqual((r['body_words'],r['slot_words'],r['frame'],r['unguarded_words'],r['new_guards']),(150,152,48,136,14));self.assertTrue(r['whole_padded_owner_equals_independent_original_substitution'])
 def test_02_independent_GNU_carry_layouts(self):
  r=self.receipt('links-v15');self.assertEqual((r['GNU_links'],r['independent_layouts']),(15,5))
 def test_03_object_order_binding_and_scratch_induction(self):
  r=self.receipt('proof-v16');self.assertEqual((r['object_order_binder_equals_all_GNU_images'],r['effective_controls']),(15,8));self.assertTrue(r['raw_original_padded_transport_in_all_five_layouts'])
 def test_04_independent_guest_and_fault_prefixes(self):
  r=self.receipt('guest-v17');self.assertEqual((r['cases'],r['executions'],r['root_reachable_words_visited'],r['access_cuts']),(1440,4320,144,392))
 def test_05_native_complete_state_and_ABI(self):
  r=self.receipt('native-v18');self.assertEqual((r['vectors'],r['positive_entries'],r['effective_C_controls'],r['SDK_type_size_offset_rejections']),(239,1434,24,62))
 def test_06_actual_caller_windows(self):
  r=self.receipt('callers-v19');self.assertEqual((r['cases'],r['executions']),(576,1728));self.assertTrue(r['all9_window_words_executed'])
 def test_07_effective_semantic_controls(self):self.assertEqual(self.receipt('controls-v19')['effective_semantic_controls'],7)
 def test_08_current_complete_image(self):self.assertTrue(c.verify_image()['passed'])
 def test_09_live_and_frozen_fingerprints(self):self.assertTrue(c.fingerprints()['passed'])
if __name__=='__main__':unittest.main()
