import json,struct,unittest
from tools.experiments import game_ten_effect_burst_1515b674_packet as p,game_ten_effect_burst_1515b674_compile as m,game_ten_effect_burst_1515b674_block as block,game_ten_effect_burst_1515b674_pool as pool
from tools.tests import game_ten_effect_burst_1515b674_guest as guest,game_ten_effect_burst_1515b674_native as native,game_ten_effect_burst_1515b674_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledTenEffectBurstTests(unittest.TestCase):
 def test_01_production_slot_and_connected_original_caller(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[0x1515B674-base:0x1515B994-base]
  self.assertEqual(slot,(p.OUT/'original-func_1515B674.bin').read_bytes());self.assertEqual(len(slot),800)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>200I',*m.bound_blob(blob,refs,syms)),slot)
  self.assertTrue(block.main()['normalization_proved']);self.assertEqual(guest.main()['executions'],564);self.assertEqual(connected.main()['executions'],624)
  print(json.dumps(dict(all200_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_pool_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],423);self.assertEqual(len(pool.main()['effective_controls']),11)
  q=json.loads((p.OUT/'qualified-inputs/burst-snapshot-strict-image.json').read_bytes());self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
