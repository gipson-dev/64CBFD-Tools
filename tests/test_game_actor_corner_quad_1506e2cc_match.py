import json,unittest
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as packet,game_actor_corner_quad_1506e2cc_match as match,game_actor_corner_quad_1506e2cc_make as make,game_actor_corner_quad_1506e2cc_image as image,game_actor_corner_quad_1506e2cc_rebases as rebases,game_actor_corner_quad_1506e2cc_interfaces as interfaces
from tools.tests import game_actor_corner_quad_1506e2cc_reference as guest,game_actor_corner_quad_1506e2cc_proof as proof,game_actor_corner_quad_1506e2cc_native as native,game_actor_corner_quad_1506e2cc_faults as faults,game_actor_corner_quad_1506e2cc_callers as callers
def report(n):return json.loads((packet.OUT/n).read_bytes())
class ActorCornerQuadTests(unittest.TestCase):
 def test_01_SDK32_and_behavioral_controls(self):
  native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['executions'],q['typed_void_s32_bridge_cases_per_profile']),(512,1536,256));self.assertEqual(len(q['effective_controls']),5)
 def test_02_complete_leaf_original_matrix_and_reference(self):
  guest.main();q=report('guest.json');self.assertEqual(q['executions'],3840);self.assertTrue(q['all104_leaf_and40_original_matrix_words_executed'])
 def test_03_symbolic_paths_and_effective_controls(self):
  proof.main();q=report('semantic-proof.json');self.assertEqual(len(q['effective_controls']),8);self.assertTrue(q['ordered_FP_operands_and_environment_equal'])
 def test_04_literal_normalized_boundaries(self):
  faults.main();q=report('faults.json');self.assertEqual((q['normalized_original_access_cut_pairs'],q['normalized_original_sparse_pairs']),(298,109))
 def test_05_actual_table_parent_and_bridge_interfaces(self):
  interfaces.main();callers.main();q=report('callers.json');self.assertEqual(q['executions'],432);self.assertTrue(q['complete_original_parent_and_both_table_dispatchers_executed'])
 def test_06_production_padder_Make_and_strict_image(self):
  match.main();make.main();image.main();p=report('pad-probe.json');q=report('private-image.json');self.assertEqual((p['guard_rows'],p['omissions'],p['relocation_guard_rows']),(33,2,4));self.assertTrue(p['bridge_whole_padded_object_identical_to_baseline']);self.assertEqual(q['whole_image_exclusions'],0)
 def test_07_actual_GNU_links_and_stale_binding_controls(self):
  rebases.main();q=report('rebases.json');self.assertEqual(q['actual_GNU_links'],16);self.assertEqual(len(q['effective_unexpected_relocation_controls']),2)
if __name__=='__main__':unittest.main()
