import json,struct,unittest
from tools.experiments import game_position_burst_dispatch_15108120_packet as p,game_position_burst_dispatch_15108120_compile as m,game_position_burst_dispatch_15108120_block as block
from tools.tests import game_position_burst_dispatch_15108120_guest as guest,game_position_burst_dispatch_15108120_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledPositionBurstDispatchTests(unittest.TestCase):
 def test_01_actual_slot_owner_original_chain_and_dispatcher(self):
  p.prepare();self.assertTrue(p.installed())
  address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x15108120-address:0x151082D0-address]
  self.assertEqual(slot,(p.OUT/'original-slot.bin').read_bytes());words=struct.unpack('>105I',slot[:420])
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],p.MANIFEST['function'])
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((p.OUT/'baseline/conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(tuple(m.bound_blob(data,refs,syms)),words);self.assertEqual(len(data),420);self.assertEqual(words[0],0x27BDFF78)
  self.assertEqual(block.main()['checked_words'],42);self.assertEqual(guest.main()['executions'],692)
  print(json.dumps(dict(all108_actual_slot_words_equal_original=True,all105_body_words_and_three_alignment_NOPs_equal=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_and_explicitly_reused_whole_image_qualification(self):
  self.assertEqual(native.main()['executions'],867)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
