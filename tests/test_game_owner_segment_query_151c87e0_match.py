import json,unittest
from tools.experiments import game_owner_segment_query_151c87e0_packet as p,game_owner_segment_query_151c87e0_owner as owner,game_owner_segment_query_151c87e0_normalization as normalization,game_owner_segment_query_151c87e0_link as link,game_owner_segment_query_151c87e0_image as image,game_owner_segment_query_151c87e0_rebases as rebases
from tools.tests import game_owner_segment_query_151c87e0_guest as guest,game_owner_segment_query_151c87e0_caller as caller,game_owner_segment_query_151c87e0_native as native,game_owner_segment_query_151c87e0_connected as connected
def reused(p):
 q=json.loads((p.OUT/'qualified-inputs/provider-regression.json').read_bytes())
 for name,digest in q['unchanged_provider_source_fingerprints'].items():
  path=p.TOOLROOT/name[6:] if name.startswith('tools/') else p.ROOT/name
  assert p.sha(path)==digest,name
 assert q['fresh_tests']==25 and q['skips']==0
 print(json.dumps(dict(fingerprinted_provider_tests_reused=25,reused_not_fresh=True,qualification_snapshots=len(p.MANIFEST['qualified_inputs']),source_installed=p.installed(),matching_credit=0)),flush=True)

class OwnerSegmentQueryTests(unittest.TestCase):
 def test_01_fresh_owner_original_ASM_and_every_image_byte(self):
  owner.main(p.TOOLROOT);normalization.prove();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0);self.assertEqual(rebases.main()['actual_GNU_links'],16)
 def test_02_guest_full_event_caller_and_original_provider_chain(self):
  self.assertEqual(guest.main()['executions'],84510);self.assertEqual(caller.main()['executions'],5120);self.assertEqual(connected.main()['executions'],2520)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],2880)
 def test_04_explicit_unchanged_provider_qualification(self):p.prepare();reused(p)
if __name__=='__main__':unittest.main()
