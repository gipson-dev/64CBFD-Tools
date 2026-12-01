"""Run actual production source/slot and reuse only the pinned complete image audit."""
import json,struct,unittest
from tools.experiments import game_path_effect_samples_1519cdb0_packet as p,game_path_effect_samples_1519cdb0_compile as m,game_path_effect_samples_1519cdb0_block as block
from tools.tests import game_path_effect_samples_1519cdb0_guest as guest,game_path_effect_samples_1519cdb0_callers as callers,game_path_effect_samples_1519cdb0_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledPathEffectSampleTests(unittest.TestCase):
 def test_01_actual_slot_original_callers_and_helper(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x1519CDB0-address:0x1519CF70-address]
  self.assertEqual(slot,(p.OUT/'original-func_1519CDB0.bin').read_bytes());words=struct.unpack('>112I',slot)
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words[:110]);self.assertEqual(len(data),440)
  self.assertEqual(words[110:],(0,0));self.assertEqual(words[0],0x27BDFF88)
  self.assertEqual(block.main()['changed_scheduling_words'],3)
  self.assertEqual(guest.main(('production',))['executions'],3088)
  self.assertEqual(callers.main()['executions'],1536)
  print(json.dumps(dict(all112_actual_slot_words_equal_original=True,body_words=110,alignment_words=2,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_and_explicitly_reused_strict_image(self):
  self.assertEqual(native.main()['executions'],4632)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
