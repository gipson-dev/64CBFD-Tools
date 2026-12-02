import json,struct,unittest
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as p,game_randomized_owner_edge_sampler_150b0a60_compile as m,game_randomized_owner_edge_sampler_150b0a60_block as block
from tools.tests import game_randomized_owner_edge_sampler_150b0a60_guest as guest,game_randomized_owner_edge_sampler_150b0a60_native as native,game_randomized_owner_edge_sampler_150b0a60_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledRandomizedOwnerEdgeSamplerTests(unittest.TestCase):
 def test_01_production_slot_and_original_caller(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[0x150B0A60-base:0x150B0C34-base]
  self.assertEqual(slot,(p.OUT/'original-func_150B0A60.bin').read_bytes());self.assertEqual(len(slot),468)
  b,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:f[1]for _,n,f,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>117I',*m.bound_blob(b,refs,syms)),slot)
  self.assertEqual(block.main()['guard_rows'],5);self.assertEqual(guest.main()['executions'],4752);self.assertEqual(connected.main()['executions'],312)
  print(json.dumps(dict(all117_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],2898);q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
