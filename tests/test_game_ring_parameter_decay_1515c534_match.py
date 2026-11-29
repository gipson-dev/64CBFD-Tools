import json,unittest
from tools.experiments import game_ring_parameter_decay_1515c534_packet as packet,game_ring_parameter_decay_1515c534_match as match,game_ring_parameter_decay_1515c534_make as make,game_ring_parameter_decay_1515c534_image as image,game_ring_parameter_decay_1515c534_rebases as rebases
from tools.tests import game_ring_parameter_decay_1515c534_reference as guest,game_ring_parameter_decay_1515c534_proof as proof,game_ring_parameter_decay_1515c534_native as native,game_ring_parameter_decay_1515c534_callers as callers
def report(n):return json.loads((packet.OUT/n).read_bytes())
class RingParameterDecayTests(unittest.TestCase):
 def test_01_SDK32_and_behavioral_controls(self):
  native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['executions']),(1869,5607));self.assertEqual(len(q['effective_controls']),4)
 def test_02_complete_leaf_original_callbacks_and_reference(self):
  guest.main();q=report('guest.json');self.assertEqual((q['executions'],q['access_cut_triples']),(5607,84));self.assertEqual(q['original_callback_words_executed'],61)
 def test_03_universal_CFG_and_effective_controls(self):
  proof.main();q=report('role-proof.json');self.assertEqual(len(q['effective_controls']),11);self.assertEqual(q['role_bisimulation']['universal_edges'],109)
 def test_04_complete_actual_second_selector8_parent(self):
  callers.main();q=report('callers.json');self.assertEqual(q['executions'],4608);self.assertTrue(q['actual_two_pointer_inner_callbacks_and_full_word_outer_result'])
 def test_05_both_complete_padders_and_guards(self):
  match.main();q=report('pad-probe.json');self.assertEqual((q['guard_rows'],q['relocation_guard_rows'],q['omissions']),(13,0,0));self.assertTrue(q['all7_raw_and_padded_neighbors_unchanged'])
 def test_06_actual_Make_and_strict_image(self):
  make.main();image.main();self.assertEqual(report('private-image.json')['whole_image_exclusions'],0)
 def test_07_GNU_links_and_unexpected_relocation_controls(self):
  rebases.main();q=report('rebases.json');self.assertEqual(q['actual_GNU_links'],16);self.assertEqual(len(q['effective_unexpected_relocation_controls']),2)
if __name__=='__main__':unittest.main()
