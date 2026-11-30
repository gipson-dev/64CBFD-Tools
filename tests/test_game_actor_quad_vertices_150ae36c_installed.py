import json,struct,unittest
from tools.experiments import game_actor_quad_vertices_150ae36c_packet as p,game_actor_quad_vertices_150ae36c_owner as owner
from tools.tests import game_actor_quad_vertices_150ae36c_guest as g,game_actor_quad_vertices_150ae36c_caller as caller,game_actor_quad_vertices_150ae36c_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledActorQuadTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_guest_and_caller(self):
  p.prepare();self.assertTrue(p.installed());a,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>144I',code,0x150ae36c-a));self.assertEqual(words,g.streams()[0]);self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object'],'func_150AE36C'),struct.pack('>144I',*words))
  self.assertEqual(code[0xadaf0:0xae5b0],(p.ROOT/'conker/conker.us.bin').read_bytes()[0xdafa0:0xdba60]);count=0
  for c in g.cases():g.check(words,c);count+=1
  self.assertEqual(count,1736)
  original=g.streams;g.streams=lambda:[original()[0],words,*original()[2:]]
  try:caller.main()
  finally:g.streams=original
  print(json.dumps(dict(production_guest_cases=count,all688_owner_words_equal_ROM=True,production_object_and_ELF_equal=True,unchanged_neighbors=4,source_installed=True)),flush=True)
 def test_02_actual_live_C_under_SDK32(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],2004)
 def test_03_explicit_unchanged_qualified_report_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_artifacts=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True,only_one_new_C_match=True)),flush=True)
if __name__=='__main__':unittest.main()
