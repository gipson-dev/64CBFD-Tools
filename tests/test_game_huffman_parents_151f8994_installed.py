import json,struct,unittest
from tools.experiments import game_huffman_parents_151f8994_packet as p
from tools.tests import game_huffman_parents_151f8994_guest as guest,game_huffman_parents_151f8994_faults as faults,game_huffman_parents_151f8994_caller as caller
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows
class InstalledHuffmanParentsTests(unittest.TestCase):
 def production_streams(self):
  p.prepare();self.assertTrue(p.installed());base,data=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];syms={n:v[1]for _,n,v,_ in symbol_rows((p.ROOT/'conker/build/conker.us.elf').read_bytes())if n};programs=guest.streams()
  for entry,n in ((guest.PAIR,110),(guest.QUAD,105)):
   words=list(struct.unpack_from('>%dI'%n,data,entry-base));body,refs=payload(p.ROOT/p.MANIFEST['object'],'func_%08X'%entry);self.assertEqual(bound_blob(body,refs,syms),words);self.assertEqual(words,programs[entry][0]);programs[entry]=[programs[entry][0],words,words,words]
  return programs
 def execute(self,module):
  programs=self.production_streams();old=guest.streams;guest.streams=lambda:programs
  try:return module.main()
  finally:guest.streams=old
 def test_01_production_object_ELF_and_original_children(self):self.assertEqual(self.execute(guest)['executions'],17408)
 def test_02_production_faults_traps_and_caller(self):
  self.assertEqual(self.execute(faults)['signed_arithmetic_trap_cases'],9);self.assertEqual(self.execute(caller)['executions'],40)
 def test_03_unchanged_private_owner_image_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_artifacts=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True,original_assembly_restorations=2,new_C_matches=0)),flush=True)
if __name__=='__main__':unittest.main()
