import json,struct,unittest
from tools.experiments import game_accumulator_burst_1515b21c_packet as p,game_accumulator_burst_1515b21c_compile as m,game_accumulator_burst_1515b21c_block as block,game_accumulator_burst_1515b21c_pool as pool
from tools.tests import game_accumulator_burst_1515b21c_guest as guest,game_accumulator_burst_1515b21c_native as native,game_accumulator_burst_1515b21c_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledAccumulatorBurstTests(unittest.TestCase):
 def test_01_production_slot_and_connected_original_caller(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[0x1515B21C-base:0x1515B5F4-base]
  self.assertEqual(slot,(p.OUT/'original-func_1515B21C.bin').read_bytes());self.assertEqual(len(slot),984)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>246I',*m.bound_blob(blob,refs,syms)),slot)
  self.assertTrue(block.main()['normalization_proved']);self.assertEqual(guest.main()['executions'],2424);self.assertEqual(connected.main()['executions'],1152)
  print(json.dumps(dict(all246_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_pool_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],1818);self.assertEqual(len(pool.main()['effective_controls']),19)
  q=json.loads((p.OUT/'qualified-inputs/burst-snapshot-strict-image.json').read_bytes());self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
