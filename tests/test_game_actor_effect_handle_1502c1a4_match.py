"""Actor effect-handle C: ABI, callbacks, scheduling guards and complete image."""
import contextlib,io,json,unittest
from tools.experiments import game_actor_effect_handle_1502c1a4_compile as q,game_actor_effect_handle_1502c1a4_image as image
from tools.tests import game_actor_effect_handle_1502c1a4_guest as guest,game_actor_effect_handle_1502c1a4_native as native
class ActorEffectHandles(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.owners();q.actual_and_abi()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['fault_prefix_executions'],n['executions'],n['negative_controls']),(2840,11360,16,1626,8520,9));self.assertEqual(g['coverage_words'],[118,117,118,118]);self.assertTrue(g['late_handle_and_id_reloads_and_provider_alias_mutations'])
  print(json.dumps(dict(stage='source-ABI-execution',guest_cases=2840,guest_executions=11360,caller_executions=16,fault_prefix_executions=1626,native_executions=8520,native_controls=9,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();i=image.image()
  self.assertEqual((r['actual_GNU_links'],i['changed_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(16,336,0,0));self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());a=json.loads((q.O/'actual-ABI-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],a['actual_Make_stages'],a['caller_functions']),(10,1,0,16,16))
  if q.LIVE:
   self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes());self.assertEqual((q.R/'conker/build/src/game_45B80.c.o').read_bytes(),(q.O/'actual-selected-caller-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=16,actual_Make_stages=16,changed_bytes=336,code_bytes=334,metadata_bytes=2,guard_rows=10,insertions=1,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
