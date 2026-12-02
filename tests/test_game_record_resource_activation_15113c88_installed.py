import json,struct,unittest
from tools.experiments import game_record_resource_activation_15113c88_packet as p,game_record_resource_activation_15113c88_compile as m,game_record_resource_activation_15113c88_block as block
from tools.tests import game_record_resource_activation_15113c88_guest as guest,game_record_resource_activation_15113c88_native as native,game_record_resource_activation_15113c88_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledRecordResourceActivationTests(unittest.TestCase):
 def test_01_production_target_caller_and_original_window(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[m.ENTRY-base:m.END-base]
  self.assertEqual(slot,(p.OUT/('original-'+m.FN+'.bin')).read_bytes());self.assertEqual(len(slot),4*m.WORDS)
  b,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:f[1]for _,n,f,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>%dI'%m.WORDS,*m.bound_blob(b,refs,syms)),slot)
  c=p.MANIFEST['caller'];self.assertEqual((p.ROOT/c['object']).read_bytes(),(m.B/c['object']).read_bytes());self.assertEqual(p.sha(p.ROOT/c['source']),c['selected_sha256'])
  self.assertEqual(block.main()['guard_rows'],19);self.assertEqual(guest.main()['executions'],11504);self.assertEqual(connected.main()['executions'],32)
  print(json.dumps(dict(all115_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,repaired_caller_complete_object_equal_baseline=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],8628);q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes())
  self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0);self.assertTrue(q['repaired_caller_complete_owner_included_and_byte_identical'])
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
