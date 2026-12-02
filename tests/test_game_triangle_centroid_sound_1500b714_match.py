"""Fresh centroid/unsigned-intensity ABI, native SDK32 and complete image."""
import contextlib,io,json,unittest
from tools.experiments import game_triangle_centroid_sound_1500b714_compile as r
from tools.experiments import game_triangle_centroid_sound_1500b714_guards as guards,game_triangle_centroid_sound_1500b714_owner as owner,game_triangle_centroid_sound_1500b714_abi as abi,game_triangle_centroid_sound_1500b714_rebases as rebases,game_triangle_centroid_sound_1500b714_image as image
from tools.tests import game_triangle_centroid_sound_1500b714_guest as guest,game_triangle_centroid_sound_1500b714_native as native
class TriangleCentroidSound(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_centroid_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):n=native.main();a=abi.main();g=guest.main()
  self.assertTrue(a['sound_twelve_word_header_and_definition_agree']);self.assertEqual((g['cases'],g['executions'],g['original_JALR_callback_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions']),(1600,6400,32,300,832,2496));self.assertEqual(g['coverage_words'],[104,103,104,104]);self.assertEqual(n['negative_controls'],8)
  print(json.dumps(dict(stage='centroid-source-ABI',guest_cases=1600,guest_executions=6400,caller_window_executions=32,fault_prefix_executions=300,native_executions=2496,native_controls=8,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_triangle_centroid_sound_1500b714_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,5,339,0,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=5,changed_bytes=339,metadata_bytes=2,symbol_positions=0,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
