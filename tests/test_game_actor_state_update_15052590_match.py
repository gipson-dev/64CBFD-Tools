"""Fresh complete-owner, literal guest and actual SDK native32 qualification."""
import unittest
from tools.experiments import game_actor_state_update_15052590_match as p
from tools.experiments import game_actor_state_update_15052590_objects as objects
from tools.experiments import game_actor_state_update_15052590_image as image
from tools.tests import game_actor_state_update_15052590_fp32 as fp32
from tools.tests import game_actor_state_update_15052590_guest as guest
from tools.tests import game_actor_state_update_15052590_native as native
from tools.tests import game_actor_state_update_15052590_abi as abi
from tools.tests import game_actor_state_update_15052590_callers as callers
from tools.tests import game_actor_state_update_15052590_boundaries as boundaries
class ActorStateUpdateTests(unittest.TestCase):
 def test_01_actual_profiles_complete_owners_and_strict_image(self):
  objects.main();image.main();r=p.json.loads((p.O/'objects.json').read_text());self.assertEqual((r['words'],r['frame'],r['guards']),(116,40,0));self.assertTrue(r['raw_byte_exact']);self.assertEqual(p.json.loads((p.O/'image-qualification.json').read_text())['exclusions'],0)
 def test_02_guest_native_ABI_callers_and_relocation_boundaries(self):
  fp32.main();guest.main();native.main();abi.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest.json').read_text())['executions'],4480);self.assertEqual(p.json.loads((p.O/'native.json').read_text())['exhaustive_heading_cases_per_profile'],65536);self.assertEqual(p.json.loads((p.O/'boundaries.json').read_text())['GNU_links'],20)
if __name__=='__main__':unittest.main()
