"""SDK32, closed scan proof, original call window and strict owner/image gates."""
import json,unittest
from tools.experiments import game_state_command_update_150f5a54_packet as packet, game_state_command_update_150f5a54_match as match, game_state_command_update_150f5a54_make as make, game_state_command_update_150f5a54_image as image, game_state_command_update_150f5a54_rebases as rebases
from tools.tests import game_state_command_update_150f5a54_native as native, game_state_command_update_150f5a54_abi as abi, game_state_command_update_150f5a54_guest as guest, game_state_command_update_150f5a54_proof as proof, game_state_command_update_150f5a54_callers as callers
class StateCommandTests(unittest.TestCase):
 def test_01_native_source_and_ABI_controls(self):
  native.main();abi.main();q=json.loads((packet.OUT/'native.json').read_bytes());self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(769,3,10));self.assertEqual(q['complete_native_public_bytes_per_case'],1184);self.assertEqual(len(json.loads((packet.OUT/'native-ABI-negative.json').read_bytes())['effective_controls']),2)
 def test_02_guest_and_inductive_scan_proof(self):
  guest.main();proof.main();q=json.loads((packet.OUT/'guest.json').read_bytes());self.assertEqual((q['executions'],q['actual_access_fault_groups'],q['required_storage_fault_groups']),(1989,138,10));self.assertTrue(q['normalized_literal_complete_states_equal']);p=json.loads((packet.OUT/'cfg-proof.json').read_bytes());self.assertEqual((p['total_terminal_structural_cases'],p['total_inductive_loop_cases'],len(p['effective_controls'])),(82,40,6))
 def test_03_original_callback_return_window(self):
  callers.main();q=json.loads((packet.OUT/'callers.json').read_bytes());self.assertEqual((q['cases'],q['connected_executions']),(133,399));self.assertTrue(q['all17_window_words_visited']);self.assertTrue(q['return_consumed_into_S2']);self.assertFalse(q['complete_parent_execution_claimed'])
 def test_04_complete_owner_padders_Make_and_ASM_image(self):
  match.main();make.main();image.main();q=json.loads((packet.OUT/'private-image.json').read_bytes());self.assertTrue(q['strict_complete_image_equal']);self.assertEqual((q['changed_bytes'],q['whole_image_exclusions']),(316,0));p=json.loads((packet.OUT/'guard-padder.json').read_bytes());self.assertEqual((p['guards'],p['insertions'],p['omissions']),(55,0,0))
 def test_05_actual_entry_rebases_and_fail_closed_controls(self):
  rebases.main();q=json.loads((packet.OUT/'rebases.json').read_bytes());self.assertEqual((q['actual_GNU_links'],len(q['fail_closed_controls'])),(16,4));self.assertTrue(q['zero_external_bindings'])
if __name__=='__main__':unittest.main()
