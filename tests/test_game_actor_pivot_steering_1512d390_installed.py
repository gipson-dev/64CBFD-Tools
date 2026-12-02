import json,struct,unittest
from tools.experiments import game_actor_pivot_steering_1512d390_packet as p,game_actor_pivot_steering_1512d390_compile as m
from tools.tests import game_actor_pivot_steering_1512d390_guest as guest,game_actor_pivot_steering_1512d390_native as native
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledActorPivotSteeringTests(unittest.TestCase):
 def test_01_direct_production_body_and_alignment(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[m.ENTRY-base:m.SLOT_END-base]
  self.assertEqual(slot,(p.OUT/('original-'+m.FN+'-slot.bin')).read_bytes());self.assertEqual(len(slot),4*m.SLOT_WORDS)
  data,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:f[1]for _,n,f,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>%dI'%m.WORDS,*m.bound_blob(data,refs,syms)),slot[:4*m.WORDS]);self.assertEqual(guest.main()['executions'],6312)
  print(json.dumps(dict(all115_body_words_and_one_alignment_word_equal_original=True,production_object_and_ELF_equal=True,guard_table_unchanged=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_and_pinned_image(self):
  self.assertEqual(native.main()['executions'],4704);q=json.loads((p.OUT/'qualified-inputs/snapshot-strict-image.json').read_bytes());self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
