"""Fresh owner/guard/image and native/guest/caller/relocation qualification."""
import unittest
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.experiments import game_directional_menu_records_150b7220_baseline as baseline
from tools.experiments import game_directional_menu_records_150b7220_objects as objects
from tools.experiments import game_directional_menu_records_150b7220_image as image
from tools.tests import game_directional_menu_records_150b7220_guards as guards
from tools.tests import game_directional_menu_records_150b7220_sdk_layout as sdk
from tools.tests import game_directional_menu_records_150b7220_guest_qualification as guest
from tools.tests import game_directional_menu_records_150b7220_native as native
from tools.tests import game_directional_menu_records_150b7220_callers as callers
from tools.tests import game_directional_menu_records_150b7220_boundaries as boundaries
class DirectionalMenuTests(unittest.TestCase):
 def test_01_fresh_owner_guards_padders_and_strict_image(self):
  baseline.main();guards.main();objects.main();image.main()
  r=p.json.loads((p.O/'objects.json').read_bytes());self.assertEqual((r['words'],r['frame'],r['guard_rows'],r['insertions'],r['omissions']),(116,128,106,0,0));self.assertTrue(r['both_complete_padders_equal']);self.assertEqual(r['generic_comparison_original_jump_label_exports'],10)
  self.assertEqual(p.json.loads((p.O/'image-qualification.json').read_bytes())['exclusions'],0)
 def test_02_execution_SDK_LTO_full_caller_and_relocations(self):
  sdk.main();guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],24576)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],18432)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],4096)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['GNU_links'],20)
if __name__=='__main__':unittest.main()
