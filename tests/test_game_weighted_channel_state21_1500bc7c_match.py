"""Fresh positive-count weighted channel ABI, native SDK32 and complete image."""
import contextlib,io,json,unittest
from tools.experiments import game_weighted_channel_state21_1500bc7c_compile as r
from tools.experiments import game_weighted_channel_state21_1500bc7c_guards as guards,game_weighted_channel_state21_1500bc7c_owner as owner,game_weighted_channel_state21_1500bc7c_abi as abi,game_weighted_channel_state21_1500bc7c_rebases as rebases,game_weighted_channel_state21_1500bc7c_image as image
from tools.tests import game_weighted_channel_state21_1500bc7c_guest as guest,game_weighted_channel_state21_1500bc7c_native as native
class WeightedChannelState21(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_weighted_channel_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):n=native.main();a=abi.main();g=guest.main()
  self.assertTrue(a['original_six_incoming_and_nine_outgoing_words_verified']);self.assertEqual((g['cases'],g['executions'],g['original_JALR_callback_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions']),(640,2560,24,255,352,1056));self.assertEqual(g['coverage_words'],[113,114,113,113]);self.assertEqual(n['negative_controls'],11)
  print(json.dumps(dict(stage='weighted-channel-source-ABI',guest_cases=640,guest_executions=2560,caller_window_executions=24,fault_prefix_executions=255,native_executions=1056,native_controls=11,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_weighted_channel_state21_1500bc7c_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,5,357,0,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=5,changed_bytes=357,metadata_bytes=2,symbol_positions=0,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
