import json,struct,unittest
from tools.experiments import game_classification_transitions_15158d2c_packet as p,game_classification_transitions_15158d2c_compile as m,game_classification_transitions_15158d2c_block as block
from tools.tests import game_classification_transitions_15158d2c_guest as guest,game_classification_transitions_15158d2c_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledClassificationTransitionsTests(unittest.TestCase):
 def test_01_production_slot_and_original_cache_and_registered_dispatcher(self):
  p.prepare();self.assertTrue(p.installed())
  base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x15158D2C-base:0x15158FA4-base]
  self.assertEqual(slot,(p.OUT/'original-func_15158D2C.bin').read_bytes());self.assertEqual(len(slot),632)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN)
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>158I',*m.bound_blob(blob,refs,syms)),slot)
  self.assertEqual(struct.unpack_from('>I',slot)[0],0x27BDFFB0)
  self.assertEqual(block.main()['changed_words'],10)
  self.assertEqual(guest.main()['executions'],520)
  print(json.dumps(dict(all158_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['selected_executions'],780)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
