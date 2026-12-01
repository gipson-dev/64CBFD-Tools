"""Validate installed owner bytes and execute its actual source and guest code."""
import json,struct,unittest
from tools.experiments import game_angle_spring_step_151172d8_packet as p,game_angle_spring_step_151172d8_compile as m,game_angle_spring_step_151172d8_block as block
from tools.tests import game_angle_spring_step_151172d8_guest as guest,game_angle_spring_step_151172d8_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledAngleSpringStepTests(unittest.TestCase):
 def test_01_actual_slot_owner_and_original_connected_helpers_and_callers(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x151172D8-address:0x151174A0-address]
  self.assertEqual(slot,(p.OUT/'original-func_151172D8.bin').read_bytes());words=struct.unpack('>114I',slot)
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words);self.assertEqual(len(data),456);self.assertEqual(words[0],0x27BDFFC8)
  self.assertEqual(block.main()['checked_words'],36);self.assertEqual(guest.main()['direct_executions'],9024)
  print(json.dumps(dict(all114_actual_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_and_explicitly_reused_strict_image_qualification(self):
  self.assertEqual(native.main()['executions'],8592)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
