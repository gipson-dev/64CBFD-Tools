"""N102 full semantic angle pair: concrete/structural, caller and complete image."""
import json,unittest
from tools.experiments import game_angle_pair_15038468_packet as packet, game_angle_pair_15038468_match as match, game_angle_pair_15038468_make as make, game_angle_pair_15038468_image as image, game_angle_pair_15038468_rebases as rebases
from tools.tests import game_angle_pair_15038468_fp32 as fp32, game_angle_pair_15038468_reference as guest, game_angle_pair_15038468_native as native, game_angle_pair_15038468_proof as proof, game_angle_pair_15038468_faults as faults, game_angle_pair_15038468_caller_audit as audit, game_angle_pair_15038468_callers as callers, game_angle_pair_15038468_annulment as annulment
def report(n):return json.loads((packet.OUT/n).read_bytes())
class AnglePairTests(unittest.TestCase):
 def test_01_concrete_backend_and_native_SDK32(self):
  fp32.main();native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['executions'],q['rounding_modes']),(924,2772,4));self.assertEqual(len(q['effective_controls']),9);self.assertEqual(len(q['specific_ABI_controls']),2);self.assertTrue(q['SDK32'])
 def test_02_complete_leaf_guest(self):
  guest.main();q=report('guest.json');self.assertEqual((q['cases'],q['executions']),(1212,3636));self.assertTrue(q['all110_reachable_words_executed']);self.assertTrue(q['normalized_literal_complete_register_state_equal'])
 def test_03_closed_FP_roles_and_annulment(self):
  proof.main();annulment.main();q=report('closed-proof.json');self.assertEqual(q['terminal_path_comparisons'],720);self.assertEqual(len(q['effective_controls']),9);self.assertEqual(report('annulment-probe.json')['incorrect_ordinary_branch_first'],-343)
 def test_04_own_access_cuts_and_sparse_faults(self):
  faults.main();q=report('faults.json');self.assertEqual((q['access_fault_groups'],q['executions']),(609,1857));self.assertEqual(len(q['sparse_cases']),10);self.assertTrue(q['normalized_literal_complete_fault_states_equal'])
 def test_05_original_callers_and_contract(self):
  audit.main();callers.main();q=report('callers.json');self.assertEqual((q['parent_cases'],q['parent_words_executed'],q['window_cases']),(432,122,144));self.assertTrue(q['all_four_original_JAL_routes_exercised']);self.assertTrue(q['six_o32_argument_words_checked'])
 def test_06_padders_actual_Make_and_strict_image(self):
  match.main();make.main();image.main();p=report('pad-probe.json');q=report('private-image.json');self.assertEqual((p['guard_rows'],p['relocation_guard_rows'],p['omissions'],p['insertions']),(13,4,0,0));self.assertTrue(p['all18_raw_and_padded_neighbors_unchanged']);self.assertEqual((q['changed_bytes'],q['target_code_changed_bytes'],q['whole_image_exclusions']),(317,315,0));self.assertTrue(q['independent_original_ASM_complete_reference_equal'])
 def test_07_actual_GNU_rebases_and_binding_controls(self):
  rebases.main();q=report('rebases.json');self.assertEqual((q['actual_GNU_links'],len(q['effective_unexpected_relocation_controls'])),(16,2));self.assertTrue(q['existing_relocations_retained_in_controls'])
if __name__=='__main__':unittest.main()
