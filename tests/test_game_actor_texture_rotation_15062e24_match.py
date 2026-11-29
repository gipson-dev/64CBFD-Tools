"""N103 semantic actor texture dispatcher: closed proof, execution and exact image."""
import json,unittest
from tools.experiments import game_actor_texture_rotation_15062e24_packet as packet, game_actor_texture_rotation_15062e24_match as match, game_actor_texture_rotation_15062e24_make as make, game_actor_texture_rotation_15062e24_image as image, game_actor_texture_rotation_15062e24_rebases as rebases
from tools.tests import game_actor_texture_rotation_15062e24_fp32 as fp32, game_actor_texture_rotation_15062e24_reference as guest, game_actor_texture_rotation_15062e24_native as native, game_actor_texture_rotation_15062e24_proof as proof, game_actor_texture_rotation_15062e24_faults as faults, game_actor_texture_rotation_15062e24_caller_audit as audit, game_actor_texture_rotation_15062e24_outer_contract as outer, game_actor_texture_rotation_15062e24_callers as callers, game_actor_texture_rotation_15062e24_constants as constants
def report(n):return json.loads((packet.OUT/n).read_bytes())
class TextureRotationTests(unittest.TestCase):
 def test_01_concrete_backend_and_native_SDK32(self):
  constants.verify();fp32.main();native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['executions'],q['rounding_modes']),(576,1728,4));self.assertEqual(len(q['effective_controls']),7);self.assertEqual(len(q['specific_ABI_controls']),2);self.assertTrue(q['SDK32'])
 def test_02_complete_leaf_and_connected_helper_guest(self):
  guest.main();q=report('guest.json');self.assertEqual((q['leaf_cases'],q['connected_original_helper_cases'],q['executions']),(1008,224,3696));self.assertTrue(q['all103_leaf_words_executed']);self.assertEqual(q['helper_executed_words'],240)
 def test_03_closed_roles_private_frame_and_termination(self):
  proof.main();q=report('role-proof.json');self.assertEqual(q['role_bisimulation']['CFG_words_covered'],103);self.assertEqual(q['role_bisimulation']['universally_quantified_edges'],96);self.assertEqual(len(q['effective_controls']),10);self.assertEqual(len(q['effective_frame_controls']),3)
 def test_04_own_access_cuts_and_sparse_faults(self):
  faults.main();q=report('faults.json');self.assertEqual((q['access_cut_groups'],q['sparse_fault_groups'],q['callback_repaired_sparse_groups']),(7428,1407,390));self.assertTrue(q['normalized_complete_register_and_memory_state_equal_at_boundaries'])
 def test_05_original_callers_and_void_contract(self):
  audit.main();outer.main();callers.main();q=report('callers.json');self.assertEqual((q['cases'],q['executions'],q['actual_original_caller_words']),(32,96,23));self.assertTrue(q['both_direct_target_JAL_routes_exercised']);self.assertTrue(report('outer-contract.json')['current_void_contract_supported_by_installed_outer_C'])
 def test_06_padders_actual_Make_and_strict_image(self):
  match.main();make.main();image.main();p=report('pad-probe.json');q=report('private-image.json');self.assertEqual((p['guard_rows'],p['relocation_guard_rows'],p['omissions'],p['insertions']),(24,2,0,0));self.assertTrue(p['all88_raw_and_padded_neighbors_unchanged']);self.assertEqual((q['changed_bytes'],q['target_code_changed_bytes'],q['whole_image_exclusions']),(334,332,0));self.assertTrue(q['independent_original_ASM_complete_reference_equal'])
 def test_07_actual_GNU_rebases_and_binding_controls(self):
  rebases.main();q=report('rebases.json');self.assertEqual((q['actual_GNU_links'],len(q['effective_unexpected_relocation_controls'])),(16,2));self.assertTrue(q['existing_relocations_retained_in_controls'])
if __name__=='__main__':unittest.main()
