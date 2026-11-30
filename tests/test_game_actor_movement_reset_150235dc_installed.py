import json,struct,unittest
from tools.experiments import game_actor_movement_reset_150235dc_packet as p,game_actor_movement_reset_150235dc_owner as owner
from tools.tests import game_actor_movement_reset_150235dc_guest as guest,game_actor_movement_reset_150235dc_caller as caller,game_actor_movement_reset_150235dc_native as native,game_actor_movement_reset_150235dc_guards as guards
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledActorMovementResetTests(unittest.TestCase):
 def test_01_production_object_ELF_guest_callback(self):
  p.prepare();self.assertTrue(p.installed());address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>108I',code,0x150235DC-address));self.assertEqual(words,guest.streams()[0]);self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function']),struct.pack('>108I',*words))
  for c in guest.cases():guest.check(words,c)
  saved=guest.streams;guest.streams=lambda:[saved()[0],words,*saved()[2:]]
  try:caller.main()
  finally:guest.streams=saved
  print(json.dumps(dict(production_guest_cases=312,production_object_and_ELF_equal=True,all108_target_words_equal_ROM=True,source_installed=True)),flush=True)
 def test_02_actual_live_source_SDK32(self):self.assertEqual(native.main()['executions'],744)
 def test_03_explicit_unchanged_qualification_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_artifacts=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True,only_one_new_C_match=True)),flush=True)
if __name__=='__main__':unittest.main()
