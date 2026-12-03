"""Fresh full-owner, ABI, guest/native and literal retail-tail qualification."""
import unittest
from tools.experiments import game_actor_death_state_15053430_match as p
from tools.experiments import game_actor_death_state_15053430_objects as objects
from tools.experiments import game_actor_death_state_15053430_image as image
from tools.tests import game_actor_death_state_15053430_fp32 as fp32
from tools.tests import game_actor_death_state_15053430_guest as guest
from tools.tests import game_actor_death_state_15053430_native as native
from tools.tests import game_actor_death_state_15053430_abi as abi
from tools.tests import game_actor_death_state_15053430_callers as callers
from tools.tests import game_actor_death_state_15053430_boundaries as boundaries
from tools.tests import game_actor_death_state_15053430_zones as zones
class ActorDeathStateTests(unittest.TestCase):
 def test_01_complete_owner_layout_proof_Make_and_image(self):
  objects.main();image.main();r=p.json.loads((p.O/'objects.json').read_text());self.assertEqual((r['words'],r['raw_words'],r['frame'],r['guards'],r['insertions'],r['omissions']),(113,111,56,9,2,0));self.assertTrue(r['all111_semantic_C_words_preserved']);self.assertEqual(p.json.loads((p.O/'image-qualification.json').read_text())['exclusions'],0)
 def test_02_guest_native_ABI_callers_and_guard_boundaries(self):
  fp32.main();guest.main();native.main();abi.main();callers.main();boundaries.main();self.assertEqual(p.json.loads((p.O/'guest-screen.json').read_text())['executions'],5800);self.assertEqual(p.json.loads((p.O/'native.json').read_text())['executions'],3417);self.assertEqual(p.json.loads((p.O/'callers.json').read_text())['direct_window_executions'],75);self.assertEqual(p.json.loads((p.O/'boundaries.json').read_text())['GNU_links'],25);zones.main();self.assertEqual(p.json.loads((p.O/'zone-boundary.json').read_text())['native_executions'],5049)
if __name__=='__main__':unittest.main()
