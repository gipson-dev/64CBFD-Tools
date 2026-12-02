"""Fresh loop/source/ABI and complete owner/image qualification."""
import contextlib,io,json,unittest
from tools.experiments import game_record_actor_mask_dispatch_15114188_compile as r
from tools.experiments import game_record_actor_mask_dispatch_15114188_guards as guards,game_record_actor_mask_dispatch_15114188_owner as owner,game_record_actor_mask_dispatch_15114188_abi as abi,game_record_actor_mask_dispatch_15114188_rebases as rebases,game_record_actor_mask_dispatch_15114188_image as image
from tools.tests import game_record_actor_mask_dispatch_15114188_guest as guest,game_record_actor_mask_dispatch_15114188_native as native
class RecordActorMaskDispatch(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_loop_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):a=abi.main();g=guest.main();n=native.main()
  self.assertTrue(a['complete_caller_object_every_byte_unchanged']);self.assertEqual((g['cases'],g['executions'],g['original_caller_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions']),(2096,8384,72,408,1216,3648));self.assertEqual(g['coverage_words'],[112]*4);self.assertEqual(n['negative_controls'],7)
  print(json.dumps(dict(stage='loop-source-ABI',guest_cases=2096,guest_executions=8384,caller_executions=72,fault_prefix_executions=408,native_executions=3648,native_controls=7,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_record_actor_mask_dispatch_15114188_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,5,360,0,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=5,changed_bytes=360,metadata_bytes=2,symbol_positions=0,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
