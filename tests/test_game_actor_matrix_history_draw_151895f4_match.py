"""Fresh ABI, loop, native and complete-image qualification."""
import contextlib,io,json,unittest
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools.experiments import game_actor_matrix_history_draw_151895f4_guards as guards,game_actor_matrix_history_draw_151895f4_owner as owner,game_actor_matrix_history_draw_151895f4_abi as abi,game_actor_matrix_history_draw_151895f4_rebases as rebases,game_actor_matrix_history_draw_151895f4_image as image
from tools.tests import game_actor_matrix_history_draw_151895f4_guest as guest,game_actor_matrix_history_draw_151895f4_native as native
class ActorMatrixHistoryDraw(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_loop_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):a=abi.main();g=guest.main();n=native.main()
  self.assertTrue(a['exact_existing_callback_C_type']);self.assertEqual((g['cases'],g['executions'],g['connected_complete_original_caller_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions']),(1974,7896,144,279,1629,4887));self.assertEqual(g['coverage_words'],[107,108,107,107]);self.assertEqual(n['negative_controls'],8)
  print(json.dumps(dict(stage='loop-source-ABI',guest_cases=1974,guest_executions=7896,caller_executions=144,fault_prefix_executions=279,native_executions=4887,native_controls=8,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_actor_matrix_history_draw_151895f4_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,3,327,0,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=3,changed_bytes=327,metadata_bytes=2,symbol_positions=0,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
