import json,struct,unittest
from tools.experiments import game_damped_motion_15158684_packet as p,game_damped_motion_15158684_compile as m,game_damped_motion_15158684_block as block
from tools.tests import game_damped_motion_15158684_guest as guest,game_damped_motion_15158684_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledDampedMotionTests(unittest.TestCase):
 def test_01_production_slot_and_original_cache_and_registered_dispatcher(self):
  p.prepare();self.assertTrue(p.installed())
  base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game']
  slot=code[0x15158684-base:0x15158920-base]
  self.assertEqual(slot,(p.OUT/'original-func_15158684.bin').read_bytes());self.assertEqual(len(slot),668)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN)
  syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>167I',*m.bound_blob(blob,refs,syms)),slot)
  self.assertEqual(struct.unpack_from('>I',slot)[0],0x27BDFFD0)
  self.assertEqual(block.main()['changed_words'],62)
  g=guest.main();self.assertEqual(g['executions'],1024);self.assertEqual(g['original_dispatch_cases'],64)
  print(json.dumps(dict(all167_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  n=native.main();self.assertEqual(n['selected_executions'],1536);self.assertEqual(n['native_original_C_dispatcher_executions'],1536)
  q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
