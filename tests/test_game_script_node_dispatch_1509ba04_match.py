"""N104 script-node dispatcher: semantic C, pointwise proof and strict image."""
import json,unittest
from tools.experiments import game_script_node_dispatch_1509ba04_packet as packet, game_script_node_dispatch_1509ba04_programs as proof, game_script_node_dispatch_1509ba04_match as match, game_script_node_dispatch_1509ba04_make as make, game_script_node_dispatch_1509ba04_image as image, game_script_node_dispatch_1509ba04_rebases as rebases, game_script_node_dispatch_1509ba04_interfaces as interfaces
from tools.tests import game_script_node_dispatch_1509ba04_reference as guest, game_script_node_dispatch_1509ba04_native as native, game_script_node_dispatch_1509ba04_faults as faults, game_script_node_dispatch_1509ba04_callers as callers
def report(n):return json.loads((packet.OUT/n).read_bytes())
class ScriptNodeDispatchTests(unittest.TestCase):
 def test_01_native_SDK32_and_effective_controls(self):
  native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['executions'],q['public_bytes_compared_per_case']),(8736,26208,806));self.assertEqual(len(q['effective_controls']),7);self.assertEqual(len(q['specific_ABI_controls']),2)
 def test_02_complete_guest_and_original_helpers(self):
  guest.main();q=report('guest.json');self.assertEqual((q['leaf_cases'],q['connected_original_helper_cases'],q['executions']),(987,3841,14484));self.assertEqual(q['reachable_leaf_words_executed'],102);self.assertTrue(q['literal_complete_raw_original_normalized_machine_state_equal'])
 def test_03_pointwise_ADDU_and_CFG_proof(self):
  proof.main();q=report('commutation-proof.json');self.assertEqual(q['changed_words'],[38,78]);self.assertEqual(q['CFG_reachable_words'],102);self.assertEqual(q['unreachable_original_and_compiler_word'],85);self.assertEqual(len(q['effective_controls']),4)
 def test_04_access_cuts_and_sparse_contract_boundaries(self):
  faults.main();q=report('faults.json');self.assertEqual((q['access_cut_groups'],q['sparse_fault_groups'],q['common_helper_contract_boundary_groups'],q['callback_repaired_sparse_groups']),(937,326,76,38));self.assertTrue(q['raw_physical_private_stack_included'])
 def test_05_original_callers_and_consistent_interfaces(self):
  interfaces.main();callers.main();q=report('callers.json');self.assertEqual((q['cases'],q['executions']),(384,1152));self.assertTrue(q['all_three_known_direct_JAL_routes_exercised']);self.assertTrue(report('caller-interfaces.json')['explicit_void_s32_in_all_three_source_owners'])
 def test_06_padders_actual_Make_and_full_image(self):
  match.main();make.main();image.main();p=report('pad-probe.json');q=report('private-image.json');self.assertEqual((p['guard_rows'],p['relocation_guard_rows'],p['omissions'],p['insertions']),(2,0,0,0));self.assertTrue(p['all16_raw_and_padded_neighbors_unchanged']);self.assertEqual((q['changed_bytes'],q['target_code_changed_bytes'],q['whole_image_exclusions']),(320,318,0));self.assertTrue(q['independent_original_ASM_complete_reference_equal']);self.assertTrue(all(r['whole_padded_object_identical_to_baseline']for r in report('caller-padded.json')))
 def test_07_actual_GNU_seams_and_unexpected_binding_controls(self):
  rebases.main();q=report('rebases.json');self.assertEqual((q['actual_GNU_links'],len(q['effective_unexpected_relocation_controls'])),(16,2));self.assertTrue(q['existing_relocations_retained_in_controls'])
if __name__=='__main__':unittest.main()
