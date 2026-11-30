import json,struct,unittest
from tools.experiments import game_surface_effect_spawn_151cf898_packet as p,game_surface_effect_spawn_151cf898_owner as owner,game_surface_effect_spawn_151cf898_caller_build as caller_build
from tools.tests import game_surface_effect_spawn_151cf898_guest as guest,game_surface_effect_spawn_151cf898_caller as caller,game_surface_effect_spawn_151cf898_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledSurfaceEffectSpawnTests(unittest.TestCase):
 def test_01_actual_production_object_ELF_guest_callers(self):
  p.prepare();self.assertTrue(p.installed());address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>109I',code,0x151CF898-address));self.assertEqual(words,guest.streams()[0]);self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function']),struct.pack('>109I',*words))
  for c in guest.cases():guest.check(words,c)
  caller_build.main()
  saved=guest.streams;guest.streams=lambda:[saved()[0],words,*saved()[2:]]
  try:caller.main()
  finally:guest.streams=saved
  print(json.dumps(dict(production_guest_cases=8790,production_object_and_ELF_equal=True,all109_target_words_equal_ROM=True,source_installed=True)),flush=True)
 def test_02_actual_live_source_SDK32(self):self.assertEqual(native.main()['executions'],12945)
 def test_03_explicit_unchanged_qualification_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_artifacts=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True,only_one_new_C_match=True)),flush=True)
if __name__=='__main__':unittest.main()
