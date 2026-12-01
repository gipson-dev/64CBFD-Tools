import json,struct,unittest
from tools.experiments import game_tagged_resource_constructor_15011d60_packet as p,game_tagged_resource_constructor_15011d60_compile as m,game_tagged_resource_constructor_15011d60_schedule as schedule
from tools.tests import game_tagged_resource_constructor_15011d60_guest as guest,game_tagged_resource_constructor_15011d60_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledTaggedResourceConstructorTests(unittest.TestCase):
 def test_01_actual_slot_body_object_and_connected_original_callback(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x15011D60-address:0x15011F20-address]
  self.assertEqual(slot,(p.OUT/'original-slot.bin').read_bytes())
  words=struct.unpack('>109I',slot[:436])
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words)
  self.assertEqual(len(data),436);self.assertEqual(words[0],0x27BDFF28)
  self.assertEqual(schedule.main()['differing_words'],14)
  self.assertEqual(guest.main()['executions'],2788)
  print(json.dumps(dict(all112_actual_slot_words_equal_original=True,all109_body_words_and_three_alignment_NOPs_equal=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_SDK32_and_explicitly_reused_whole_image_qualification(self):
  self.assertEqual(native.main()['executions'],1515)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'))
  self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
