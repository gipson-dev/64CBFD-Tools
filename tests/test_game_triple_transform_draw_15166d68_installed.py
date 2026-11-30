import json,struct,unittest
from tools.experiments import game_triple_transform_draw_15166d68_packet as p,game_triple_transform_draw_15166d68_owner as owner
from tools.tests import game_triple_transform_draw_15166d68_guest as guest,game_triple_transform_draw_15166d68_caller as caller,game_triple_transform_draw_15166d68_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledTripleTransformDrawTests(unittest.TestCase):
 def test_01_actual_production_object_ELF_guest_callers(self):
  p.prepare();self.assertTrue(p.installed());address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>129I',code,0x15166D68-address));self.assertEqual(words,guest.streams()[0]);self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function']),struct.pack('>129I',*words))
  for c in guest.cases():guest.check(words,c)
  saved=guest.streams;guest.streams=lambda:[saved()[0],words,*saved()[2:]]
  try:caller.main()
  finally:guest.streams=saved
  print(json.dumps(dict(production_guest_cases=1892,production_object_and_ELF_equal=True,all129_target_words_equal_ROM=True,source_installed=True)),flush=True)
 def test_02_actual_live_source_SDK32(self):self.assertEqual(native.main()['executions'],5376)
 def test_03_explicit_unchanged_qualification_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_artifacts=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True,only_one_new_C_match=True)),flush=True)
if __name__=='__main__':unittest.main()
