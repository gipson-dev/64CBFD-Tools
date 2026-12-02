import json,struct,unittest
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as p,game_attached_effect_renderer_15155cfc_compile as m,game_attached_effect_renderer_15155cfc_block as block
from tools.tests import game_attached_effect_renderer_15155cfc_guest as guest,game_attached_effect_renderer_15155cfc_native as native,game_attached_effect_renderer_15155cfc_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledAttachedEffectRendererTests(unittest.TestCase):
 def test_01_production_slot_and_original_callers(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[0x15155CFC-base:0x15155EF8-base]
  self.assertEqual(slot,(p.OUT/'original-func_15155CFC.bin').read_bytes());self.assertEqual(len(slot),508)
  b,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:f[1]for _,n,f,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>127I',*m.bound_blob(b,refs,syms)),slot)
  self.assertEqual(block.main()['guard_rows'],4);self.assertEqual(guest.main()['executions'],2816);self.assertEqual(connected.main()['executions'],2048)
  print(json.dumps(dict(all127_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],2112);q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
