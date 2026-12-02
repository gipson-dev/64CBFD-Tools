"""Fresh source/ABI and complete-owner/image qualification, either tools copy."""
import contextlib,io,json,unittest
from tools.experiments import game_actor_effect_sound_15138120_compile as r
from tools.experiments import game_actor_effect_sound_15138120_guards as guard,game_actor_effect_sound_15138120_owner as owner,game_actor_effect_sound_15138120_abi as abi,game_actor_effect_sound_15138120_callers as callers,game_actor_effect_sound_15138120_rebases as rebases,game_actor_effect_sound_15138120_image as image
from tools.tests import game_actor_effect_sound_15138120_guest as guest,game_actor_effect_sound_15138120_native as native
class ActorEffectSound(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):
   guard.main();callers.main();r.evaluate('selected',r.BODY);guard.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):a=abi.main();g=guest.main();n=native.main()
  self.assertEqual((a['caller_count'],g['cases'],g['executions'],g['original_caller_window_executions'],n['cases'],n['executions']),(3,1940,5820,162,1301,3903))
  self.assertEqual(g['coverage_words'],[112]*3);self.assertEqual(n['negative_controls'],7)
  print(json.dumps(dict(stage='source-ABI',guest_cases=g['cases'],guest_executions=g['executions'],caller_executions=g['original_caller_window_executions'],fault_prefix_executions=g['fired_fault_prefix_executions'],native_executions=n['executions'],native_controls=7,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_actor_effect_sound_15138120_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(12,6,356,2,0))
  self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=12,actual_stages=6,changed_bytes=356,metadata_bytes=16,symbol_positions=2,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
