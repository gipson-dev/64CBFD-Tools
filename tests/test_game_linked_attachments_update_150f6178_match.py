"""SDK32, literal guest, full callback, closed normalization and image gates."""
import json,unittest
from tools.experiments import game_linked_attachments_update_150f6178_packet as packet, game_linked_attachments_update_150f6178_match as match, game_linked_attachments_update_150f6178_make as make, game_linked_attachments_update_150f6178_image as image, game_linked_attachments_update_150f6178_rebases as rebases
from tools.tests import game_linked_attachments_update_150f6178_native as native, game_linked_attachments_update_150f6178_abi as abi, game_linked_attachments_update_150f6178_guest as guest, game_linked_attachments_update_150f6178_proof as proof, game_linked_attachments_update_150f6178_callers as callers
class LinkedAttachmentsTests(unittest.TestCase):
 def test_01_native_source_and_ABI_controls(self):
  native.main();abi.main();q=json.loads((packet.OUT/'native.json').read_bytes());self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(392,3,10));self.assertEqual(q['complete_canonical_public_bytes_per_case'],6656);self.assertEqual(len(json.loads((packet.OUT/'native-ABI-negative.json').read_bytes())['effective_controls']),2)
 def test_02_guest_and_closed_observation_relation(self):
  guest.main();proof.main();q=json.loads((packet.OUT/'guest.json').read_bytes());self.assertEqual((q['executions'],q['access_fault_triples']),(1344,189));self.assertTrue(q['normalized_literal_complete_states_equal']);self.assertEqual(json.loads((packet.OUT/'cfg-proof.json').read_bytes())['structural_paths'],52)
 def test_03_complete_original_callback_dispatcher(self):
  callers.main();q=json.loads((packet.OUT/'callers.json').read_bytes());self.assertEqual((q['cases'],q['connected_executions']),(384,3456));self.assertTrue(q['all45_parent_words_visited']);self.assertTrue(q['three_return_poison_values_ignored'])
 def test_04_complete_owner_padders_Make_and_original_ASM_image(self):
  match.main();make.main();image.main();q=json.loads((packet.OUT/'private-image.json').read_bytes());self.assertTrue(q['strict_complete_image_equal']);self.assertEqual((q['changed_bytes'],q['whole_image_exclusions']),(366,0));p=json.loads((packet.OUT/'guard-padder.json').read_bytes());self.assertEqual((p['guards'],p['insertions'],p['omissions']),(42,3,0))
 def test_05_actual_rebases_and_fail_closed_controls(self):
  rebases.main();q=json.loads((packet.OUT/'rebases.json').read_bytes());self.assertEqual((q['actual_GNU_links'],len(q['fail_closed_controls'])),(16,4))
if __name__=='__main__':unittest.main()
