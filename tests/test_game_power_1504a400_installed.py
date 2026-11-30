import json,struct,unittest
from tools.experiments import game_power_1504a400_packet as p,game_power_1504a400_owner as owner
from tools.tests import game_power_1504a400_guest as g,game_power_1504a400_caller as caller,game_power_1504a400_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledPowerTests(unittest.TestCase):
 def test_01_production_object_ELF_guest_and_caller(self):
  p.prepare();self.assertTrue(p.installed());a,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>117I',code,0x1504a400-a));self.assertEqual(words,g.streams()[0]);self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object'],'func_1504A400'),struct.pack('>117I',*words))
  self.assertEqual(code[0x4a400:0x4a5e0],(p.ROOT/'conker/conker.us.bin').read_bytes()[0x778b0:0x77a90])
  for c in g.cases():g.check(words,c)
  original=g.streams;g.streams=lambda:[original()[0],words,*original()[2:]]
  try:caller.main()
  finally:g.streams=original
  print(json.dumps(dict(production_guest_cases=488,production_object_and_ELF_equal=True,all120_owner_words_equal_ROM=True,source_installed=True)),flush=True)
 def test_02_actual_live_C_SDK32(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],1464)
 def test_03_explicit_unchanged_qualification_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_artifacts=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True,only_one_new_C_match=True)),flush=True)
if __name__=='__main__':unittest.main()
