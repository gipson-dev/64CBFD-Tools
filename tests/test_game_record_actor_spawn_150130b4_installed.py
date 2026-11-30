import json,struct,unittest
from tools.experiments import game_record_actor_spawn_150130b4_packet as p
from tools.tests import game_record_actor_spawn_150130b4_reference as g,game_record_actor_spawn_150130b4_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledRecordActorSpawnTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_independent_contract(self):
  p.prepare();self.assertTrue(p.installed());address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>406I',code,g.ENTRY-address));self.assertEqual(words,g.stream('original'))
  raw,refs=g.payload(p.ROOT/p.MANIFEST['object'],'func_150130B4');syms={n:g.COPY if n=='memcpy'else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};self.assertEqual(g.bound_blob(raw,refs,syms),words);count=0
  for c in g.cases():
   model=g.Contract(c);model.run();machine=g.Oracle(words,c);machine.run();self.assertEqual((machine.r[2],machine.calls,machine.observed,g.public(machine.memory)),(1,model.calls,model.observed,g.public(model.m)));count+=1
  self.assertEqual(count,1433);print(json.dumps(dict(actual_production_ELF_and_object=True,cases=count,executions=count,source_installed=True)),flush=True)
 def test_02_live_source_SDK32_and_effective_controls(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],8022)
 def test_03_explicit_unchanged_qualified_report_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_snapshots=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True)),flush=True)
if __name__=='__main__':unittest.main()
