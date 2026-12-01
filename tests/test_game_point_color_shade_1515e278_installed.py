"""Validate installed owner bytes and execute its actual source and guest code."""
import json,struct,unittest
from tools.experiments import game_point_color_shade_1515e278_packet as p,game_point_color_shade_1515e278_compile as m,game_point_color_shade_1515e278_block as block
from tools.tests import game_point_color_shade_1515e278_guest as guest,game_point_color_shade_1515e278_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledPointColorShadeTests(unittest.TestCase):
 def test_01_actual_slot_owner_and_original_connected_helpers_and_callers(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x1515E278-address:0x1515E43C-address]
  self.assertEqual(slot,(p.OUT/'original-func_1515E278.bin').read_bytes());words=struct.unpack('>113I',slot)
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words);self.assertEqual(len(data),452);self.assertEqual(words[0],0x27BDFFA0)
  self.assertEqual(block.main()['checked_words'],18);self.assertEqual(guest.main()['executions'],1553)
  print(json.dumps(dict(all113_actual_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_and_explicitly_reused_strict_image_qualification(self):
  self.assertEqual(native.main()['executions'],13824)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
