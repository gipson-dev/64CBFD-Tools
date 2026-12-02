"""Fresh weighted-vertex ABI, loop, SDK32 and complete-image qualification."""
import contextlib,io,json,unittest
from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_compile as r
from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_guards as guards,game_interpolated_vertex_emitter_1500b1f4_owner as owner,game_interpolated_vertex_emitter_1500b1f4_abi as abi,game_interpolated_vertex_emitter_1500b1f4_rebases as rebases,game_interpolated_vertex_emitter_1500b1f4_image as image
from tools.tests import game_interpolated_vertex_emitter_1500b1f4_guest as guest,game_interpolated_vertex_emitter_1500b1f4_native as native
class InterpolatedVertexEmitter(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_vertex_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):a=abi.main();g=guest.main();n=native.main()
  self.assertTrue(a['actual_callback_counts_fit_weight_extent']);self.assertEqual((g['cases'],g['executions'],g['original_JALR_callback_window_executions'],n['cases'],n['executions']),(1312,5248,28,688,2064));self.assertEqual(g['coverage_words'],[111]*4);self.assertGreater(g['padded_original_fault_prefix_executions'],0);self.assertEqual(n['negative_controls'],7)
  print(json.dumps(dict(stage='vertex-source-ABI',guest_cases=1312,guest_executions=5248,caller_window_executions=28,fault_prefix_executions=g['padded_original_fault_prefix_executions'],native_executions=2064,native_controls=7,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,5,359,2,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=5,changed_bytes=359,metadata_bytes=12,symbol_positions=2,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
