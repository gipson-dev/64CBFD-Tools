import json,struct,unittest
from tools.experiments import game_timed_packet_renderer_1515bbf0_packet as p,game_timed_packet_renderer_1515bbf0_compile as m,game_timed_packet_renderer_1515bbf0_block as block
from tools.tests import game_timed_packet_renderer_1515bbf0_guest as guest,game_timed_packet_renderer_1515bbf0_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledPacketRendererTests(unittest.TestCase):
 def test_01_production_slot_and_original_dispatcher(self):
  p.prepare();self.assertTrue(p.installed())
  base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x1515BBF0-base:0x1515BE50-base]
  self.assertEqual(slot,(p.OUT/'original-func_1515BBF0.bin').read_bytes());self.assertEqual(len(slot),608)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN)
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>151I',*m.bound_blob(blob,refs,syms))+bytes(4),slot)
  self.assertEqual(struct.unpack_from('>I',slot)[0],0x27BDFF88)
  self.assertTrue(block.main()['normalization_proved'])
  self.assertEqual(guest.main()['executions'],2048)
  print(json.dumps(dict(all152_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],1314)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
