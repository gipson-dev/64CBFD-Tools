import json,struct,unittest
from tools.experiments import game_timed_point_effect_15156b54_packet as p,game_timed_point_effect_15156b54_compile as m,game_timed_point_effect_15156b54_block as block
from tools.tests import game_timed_point_effect_15156b54_guest as guest,game_timed_point_effect_15156b54_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledTimedPointEffectTests(unittest.TestCase):
 def test_01_production_slot_and_original_dispatcher_consumer(self):
  p.prepare();self.assertTrue(p.installed())
  base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x15156B54-base:0x15156D24-base]
  self.assertEqual(slot,(p.OUT/'original-func_15156B54.bin').read_bytes());self.assertEqual(len(slot),464)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN)
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>116I',*m.bound_blob(blob,refs,syms)),slot)
  self.assertEqual(struct.unpack_from('>I',slot)[0],0x27BDFF90)
  self.assertEqual(block.main()['changed_words'],36)
  self.assertEqual(guest.main()['executions'],3088)
  print(json.dumps(dict(all116_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],4632)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
