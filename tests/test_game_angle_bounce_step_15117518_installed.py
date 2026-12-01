"""Execute actual production source/words and retain strict image qualification."""
import json,struct,unittest
from tools.experiments import game_angle_bounce_step_15117518_packet as p,game_angle_bounce_step_15117518_compile as m,game_angle_bounce_step_15117518_block as block
from tools.tests import game_angle_bounce_step_15117518_guest as guest,game_angle_bounce_step_15117518_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledAngleBounceStepTests(unittest.TestCase):
 def test_01_actual150_word_slot_owner_helpers_and_both_wrappers(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x15117518-address:0x15117770-address]
  self.assertEqual(slot,(p.OUT/'original-func_15117518.bin').read_bytes());words=struct.unpack('>150I',slot)
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words);self.assertEqual(len(data),600);self.assertEqual(words[0],0x27BDFFC0)
  self.assertEqual(block.main()['overapproximated_return_paths'],545);self.assertEqual(guest.main()['executions'],9762)
  print(json.dumps(dict(all150_actual_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_and_explicitly_reused_strict_image(self):
  self.assertEqual(native.main()['executions'],9138)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
