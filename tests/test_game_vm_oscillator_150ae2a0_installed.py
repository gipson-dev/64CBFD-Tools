import csv,json,struct,unittest
from tools.experiments import game_vm_oscillator_150ae2a0_packet as p,game_vm_oscillator_150ae2a0_owner as owner
from tools.tests import game_vm_oscillator_150ae2a0_guest as g,game_vm_oscillator_150ae2a0_unwind as unwind,game_vm_oscillator_150ae2a0_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledVMOscillatorTests(unittest.TestCase):
 def test_01_actual_ELF_object_and_guest_semantics(self):
  p.prepare();self.assertTrue(p.installed());address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>47I',code,g.ENTRY-address));self.assertEqual(words,g.streams()[0])
  for name,entry,length in [('func_150ADAF0',0x150adaf0,1936),('func_150AE280',0x150ae280,24),('func_150AE2A0',g.ENTRY,188)]:self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object'],name),code[entry-address:entry-address+length])
  count=0
  for c in g.cases():
   model=g.Semantics(c);model.run();machine=g.Machine(words,c);self.assertIsNone(g.finish(machine));self.assertEqual((machine.r[2],machine.calls,g.public(machine.memory)),(1,model.calls,g.public(model.m)));self.assertTrue(g.saved(machine));count+=1
  self.assertEqual(count,662);print(json.dumps(dict(actual_production_ELF_and_object=True,cases=count,executions=count,source_installed=True)),flush=True)
 def test_02_live_source_SDK32(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],2178)
 def test_03_live_unwind_and_classification(self):
  p.prepare();address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];old=unwind.stream
  def actual(kind):return(code[0xadaf0:0xae280],code[0xae280:0xae298])if kind=='generated'else old(kind)
  unwind.stream=actual
  try:unwind.main()
  finally:unwind.stream=old
  rows={r['function']:r for r in csv.DictReader((p.ROOT/'conker/progress.csv').open())}
  self.assertEqual([rows[n]['language']for n in ['func_150ADAF0','func_150AE280','func_150AE2A0']],['asm','asm','c'])
  for n,v in p.MANIFEST['predicted_progress'].items():self.assertEqual(p.sha(p.ROOT/n),v['sha256'])
  print(json.dumps(dict(handwritten_functions_C_credit=0,new_C_matches=1,explicit_reused_qualified_snapshots=len(p.MANIFEST['qualified_inputs']),classification_verified=True)),flush=True)
if __name__=='__main__':unittest.main()
