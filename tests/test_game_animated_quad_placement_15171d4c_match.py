"""Fresh quad ABI, alias, native and whole-image qualification."""
import contextlib,io,json,unittest
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools.experiments import game_animated_quad_placement_15171d4c_guards as guards,game_animated_quad_placement_15171d4c_owner as owner,game_animated_quad_placement_15171d4c_abi as abi,game_animated_quad_placement_15171d4c_rebases as rebases,game_animated_quad_placement_15171d4c_image as image
from tools.tests import game_animated_quad_placement_15171d4c_guest as guest,game_animated_quad_placement_15171d4c_native as native
class AnimatedQuadPlacement(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_quad_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):a=abi.main();g=guest.main();n=native.main()
  self.assertTrue(a['exact_existing_fourteen_argument_void_type']);self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions']),(1234,4936,256,321,1095,3285));self.assertEqual(g['coverage_words'],[110,109,110,110]);self.assertEqual(n['negative_controls'],7)
  print(json.dumps(dict(stage='quad-source-ABI',guest_cases=1234,guest_executions=4936,caller_window_executions=256,fault_prefix_executions=321,native_executions=3285,native_controls=7,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_animated_quad_placement_15171d4c_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,3,335,0,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=3,changed_bytes=335,metadata_bytes=2,symbol_positions=0,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
