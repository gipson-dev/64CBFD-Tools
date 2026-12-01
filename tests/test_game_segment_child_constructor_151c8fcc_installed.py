import json,struct,unittest
from tools.experiments import game_segment_child_constructor_151c8fcc_packet as p,game_segment_child_constructor_151c8fcc_compile as m
from tools.tests import game_segment_child_constructor_151c8fcc_symbolic as symbolic,game_segment_child_constructor_151c8fcc_guest as guest,game_segment_child_constructor_151c8fcc_native as native,game_segment_child_constructor_151c8fcc_caller as caller
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledSegmentChildConstructorTests(unittest.TestCase):
 def test_01_actual_production_words_original_contract_and_caller(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  words=struct.unpack_from('>115I',code,0x151C8FCC-address)
  self.assertEqual(struct.pack('>115I',*words),(p.OUT/'original-function.bin').read_bytes())
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words)
  self.assertEqual(symbolic.main()['paths'],4)
  self.assertEqual(guest.main()['executions'],5504)
  self.assertEqual(caller.main()['original_caller_words'],587)
  print(json.dumps(dict(all115_actual_production_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_SDK32_and_pinned_image_qualification(self):
  self.assertEqual(native.main()['executions'],8256)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'))
  self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
