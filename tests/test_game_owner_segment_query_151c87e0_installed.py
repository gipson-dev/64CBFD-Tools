import json,struct,unittest
from tools.experiments import game_owner_segment_query_151c87e0_packet as p,game_owner_segment_query_151c87e0_owner as owner
from tools.tests import game_owner_segment_query_151c87e0_guest as guest,game_owner_segment_query_151c87e0_caller as caller,game_owner_segment_query_151c87e0_native as native,game_owner_segment_query_151c87e0_connected as connected
from tools.experiments.game_actor_classifier_candidates import sections
def reused(p):
 q=json.loads((p.OUT/'qualified-inputs/provider-regression.json').read_bytes())
 for name,digest in q['unchanged_provider_source_fingerprints'].items():
  path=p.TOOLROOT/name[6:] if name.startswith('tools/') else p.ROOT/name
  assert p.sha(path)==digest,name
 assert q['fresh_tests']==25 and q['skips']==0
 print(json.dumps(dict(fingerprinted_provider_tests_reused=25,reused_not_fresh=True,qualification_snapshots=len(p.MANIFEST['qualified_inputs']),source_installed=p.installed(),matching_credit=0)),flush=True)

class InstalledOwnerSegmentQueryTests(unittest.TestCase):
 def test_01_actual_production_words_original_caller_and_providers(self):
  p.prepare();self.assertTrue(p.installed());address,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];words=list(struct.unpack_from('>111I',code,0x151C87E0-address));self.assertEqual(words,guest.streams()[0]);self.assertEqual(owner.bound(p.ROOT/p.MANIFEST['object']),struct.pack('>111I',*words))
  for c in guest.cases():guest.check(words,c)
  saved=guest.streams;guest.streams=lambda:[saved()[0],saved()[1],words,*saved()[3:]]
  try:caller.main();connected.main()
  finally:guest.streams=saved
  print(json.dumps(dict(production_guest_cases=16902,production_object_and_ELF_equal=True,all111_target_words_equal_ROM=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_actual_live_C_SDK32(self):self.assertEqual(native.main()['executions'],2880)
 def test_03_explicit_unchanged_qualification_reuse(self):p.prepare();reused(p)
if __name__=='__main__':unittest.main()
