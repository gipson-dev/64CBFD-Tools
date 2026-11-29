import json,unittest
from tools.experiments import game_ring_motion_update_1515c388_packet as packet,game_ring_motion_update_1515c388_match as match,game_ring_motion_update_1515c388_make as make,game_ring_motion_update_1515c388_image as image,game_ring_motion_update_1515c388_rebases as rebases
from tools.tests import game_ring_motion_update_1515c388_reference as guest,game_ring_motion_update_1515c388_proof as proof,game_ring_motion_update_1515c388_native as native,game_ring_motion_update_1515c388_callers as callers
def report(n):return json.loads((packet.OUT/n).read_bytes())
class RingMotionUpdateTests(unittest.TestCase):
 def test_01_SDK32_and_behavioral_controls(self):
  native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['executions']),(1336,4008));self.assertEqual(len(q['effective_controls']),4)
 def test_02_complete_leaf_original_callbacks_and_reference(self):
  guest.main();q=report('guest.json');self.assertEqual((q['executions'],q['access_cut_triples']),(22485,176));self.assertEqual(q['original_callback_words_executed'],61)
 def test_03_universal_CFG_and_effective_controls(self):
  proof.main();q=report('role-proof.json');self.assertEqual(len(q['effective_controls']),10);self.assertEqual(q['role_bisimulation']['universal_edges'],99)
 def test_04_complete_actual_selector8_parent(self):
  callers.main();q=report('callers.json');self.assertEqual(q['executions'],3072);self.assertTrue(q['actual_two_pointer_inner_callbacks_and_full_word_outer_result'])
 def test_05_both_complete_padders_and_guards(self):
  match.main();q=report('pad-probe.json');self.assertEqual((q['guard_rows'],q['relocation_guard_rows'],q['omissions']),(21,2,0));self.assertTrue(q['all7_raw_and_padded_neighbors_unchanged'])
 def test_06_actual_Make_and_strict_image(self):
  make.main();image.main();self.assertEqual(report('private-image.json')['whole_image_exclusions'],0)
 def test_07_GNU_links_and_unexpected_relocation_controls(self):
  rebases.main();q=report('rebases.json');self.assertEqual(q['actual_GNU_links'],16);self.assertEqual(len(q['effective_unexpected_relocation_controls']),2)
if __name__=='__main__':unittest.main()
