"""Full actor flag recovery: native/guest, layout, ABI, guards and strict image."""
import json,unittest
from tools.experiments import game_actor_category_flags_15039cc8_packet as packet, game_actor_category_flags_15039cc8_layout as layout, game_actor_category_flags_15039cc8_interface as interface, game_actor_category_flags_15039cc8_match as match, game_actor_category_flags_15039cc8_make as make, game_actor_category_flags_15039cc8_image as image, game_actor_category_flags_15039cc8_rebases as rebases
from tools.tests import game_actor_category_flags_15039cc8_reference as guest, game_actor_category_flags_15039cc8_native as native, game_actor_category_flags_15039cc8_proof as proof, game_actor_category_flags_15039cc8_faults as faults
def report(name):return json.loads((packet.OUT/name).read_bytes())
class ActorCategoryFlagsTests(unittest.TestCase):
 def test_01_native_real_SDK_fields_and_contract(self):
  native.main();q=report('native.json');self.assertEqual((q['cases_per_profile'],q['rounding_modes'],q['complete_public_bytes_per_case']),(2288,4,3441));self.assertEqual(len(q['effective_controls']),12);self.assertEqual(len(q['specific_ABI_controls']),2);self.assertTrue(q['real_proposed_SDK_structs_and_functions_headers']);self.assertTrue(all(not x['private_compilation_reused']for x in q['profiles']))
 def test_02_complete_connected_original_caller_and_guest(self):
  guest.main();q=report('guest.json');self.assertEqual((q['cases'],q['executions'],q['complete_original_caller_cases']),(2408,7224,134));self.assertTrue(q['all126_CFG_words_executed']);self.assertTrue(q['all11_caller_words_executed']);self.assertTrue(q['complete_memory_calls_V0_all_FPR_FCSR_and_ordered_accesses_equal'])
 def test_03_closed_edges_and_access_faults(self):
  proof.main();faults.main();p=report('role-proof.json');f=report('faults.json');self.assertEqual((p['universally_quantified_edges'],len(p['effective_controls'])),(119,7));self.assertTrue(p['arbitrary_public_alias_write_histories']);self.assertEqual(p['termination']['all_unsigned_byte_counts'],256);self.assertEqual((f['access_fault_groups'],len(f['sparse_storage_cases'])),(644,15));self.assertTrue(f['original_normalized_literal_complete_fault_states_equal'])
 def test_04_complete_layout_and_dependent_caller_owner(self):
  layout.main();interface.main();p=report('layout-witness.json');q=report('interface-audit.json');self.assertEqual((p['preexisting_fields'],p['constant_values_compared'],p['actor_size']),(323,646,812));self.assertTrue(p['IDO_and_native_SDK32_witnesses_equal']);self.assertEqual(q['all_caller_owner_raw_functions_and_bindings_unchanged'],89);self.assertTrue(q['both_complete_caller_padded_owners_identical_to_frozen'])
 def test_05_padders_GNU_Make_and_complete_image(self):
  match.main();make.main();image.main();p=report('pad-probe.json');q=report('private-image.json');self.assertEqual((p['guard_rows'],p['relocation_guard_rows'],p['omissions'],p['insertions']),(26,4,0,0));self.assertTrue(p['all18_raw_and_padded_neighbors_unchanged']);self.assertTrue(p['all49_exported_labels_preserved']);self.assertEqual((q['changed_bytes'],q['target_code_changed_bytes'],q['whole_image_exclusions']),(491,394,0));self.assertTrue(q['target_size_and_three_exact_serialization_cycles_only']);self.assertTrue(q['independent_original_ASM_complete_reference_equal'])
 def test_06_actual_entry_seams_and_failclosed_relocations(self):
  rebases.main();q=report('rebases.json');self.assertEqual((q['actual_GNU_links'],len(q['effective_unexpected_relocation_controls'])),(16,2));self.assertTrue(q['existing_relocations_retained_in_controls'])
if __name__=='__main__':unittest.main()
