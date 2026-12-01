import json,struct,unittest
from tools.experiments import game_paired_oscillation_emitter_1515ab88_packet as p,game_paired_oscillation_emitter_1515ab88_compile as m,game_paired_oscillation_emitter_1515ab88_block as block
from tools.tests import game_paired_oscillation_emitter_1515ab88_guest as guest,game_paired_oscillation_emitter_1515ab88_native as native,game_paired_oscillation_emitter_1515ab88_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledPairedEmitterTests(unittest.TestCase):
 def test_01_production_slot_and_original_dispatcher_and_helpers(self):
  p.prepare();self.assertTrue(p.installed())
  base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x1515AB88-base:0x1515AF90-base]
  self.assertEqual(slot,(p.OUT/'original-func_1515AB88.bin').read_bytes());self.assertEqual(len(slot),1032)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN)
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>257I',*m.bound_blob(blob,refs,syms))+bytes(4),slot)
  self.assertEqual(struct.unpack_from('>I',slot)[0],0x27BDFEF0)
  self.assertTrue(block.main()['normalization_proved'])
  self.assertEqual(guest.main()['executions'],1296)
  self.assertEqual(connected.main()['original_dispatcher_and_helper_executions'],384)
  print(json.dumps(dict(all257_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],981)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
