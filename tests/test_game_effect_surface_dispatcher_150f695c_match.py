"""Source, literal guest, callback ABI, two-owner image and relocation gates."""
import json,unittest
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as packet, game_effect_surface_dispatcher_150f695c_interfaces as interfaces, game_effect_surface_dispatcher_150f695c_match as match, game_effect_surface_dispatcher_150f695c_make as make, game_effect_surface_dispatcher_150f695c_image as image, game_effect_surface_dispatcher_150f695c_rebases as rebases
from tools.tests import game_effect_surface_dispatcher_150f695c_native as native, game_effect_surface_dispatcher_150f695c_abi as abi, game_effect_surface_dispatcher_150f695c_guest as guest, game_effect_surface_dispatcher_150f695c_proof as proof, game_effect_surface_dispatcher_150f695c_callers as callers
class EffectSurfaceTests(unittest.TestCase):
 def test_01_native_source_and_ABI_controls(self):
  native.main();abi.main();q=json.loads((packet.OUT/'native.json').read_bytes());self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(400,3,9));self.assertEqual(len(json.loads((packet.OUT/'native-ABI-negative.json').read_bytes())['effective_controls']),2)
 def test_02_guest_and_boolean_observation_relation(self):
  guest.main();proof.main();q=json.loads((packet.OUT/'guest.json').read_bytes());self.assertEqual((q['executions'],q['access_fault_pairs']),(1920,130));self.assertTrue(q['all103_words_executed'])
 def test_03_original_callback_window_and_return_liveness(self):
  callers.main();q=json.loads((packet.OUT/'callers.json').read_bytes());self.assertEqual((q['fixtures'],q['connected_executions']),(288,1728));self.assertTrue(q['both_loop_and_exit_continuations_checked']);self.assertFalse(q['complete_original_parent_execution_claimed'])
 def test_04_complete_owners_padders_Make_and_original_ASM_image(self):
  interfaces.main();match.main();make.main();image.main();q=json.loads((packet.OUT/'private-image.json').read_bytes());self.assertTrue(q['strict_complete_image_equal']);self.assertEqual((q['changed_bytes'],q['whole_image_exclusions']),(335,0))
 def test_05_actual_rebases_and_fail_closed_controls(self):
  rebases.main();q=json.loads((packet.OUT/'rebases.json').read_bytes());self.assertEqual((q['actual_GNU_links'],len(q['fail_closed_controls'])),(16,4))
if __name__=='__main__':unittest.main()
