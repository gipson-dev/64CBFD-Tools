"""Two-owner Make, strict image, SDK ABI and complete connected guest qualification."""
import unittest
from tools.experiments import game_stage_threshold_factory_1516295c_match as p
from tools.experiments import game_stage_threshold_factory_1516295c_objects as objects
from tools.experiments import game_stage_threshold_factory_1516295c_caller_source as caller_source
from tools.experiments import game_stage_threshold_factory_1516295c_image as image
from tools.tests import game_stage_threshold_factory_1516295c_guest_qualification as guest
from tools.tests import game_stage_threshold_factory_1516295c_native as native
from tools.tests import game_stage_threshold_factory_1516295c_abi as abi
from tools.tests import game_stage_threshold_factory_1516295c_callers as callers
from tools.tests import game_stage_threshold_factory_1516295c_boundaries as boundaries
class StageThresholdFactoryTests(unittest.TestCase):
 def test_01_two_complete_owners_Make_layout_and_image(self):
  objects.main();caller_source.main();image.main();r=p.json.loads((p.O/'objects.json').read_bytes());self.assertEqual((r['words'],r['frame'],r['guards'],r['insertions'],r['omissions']),(115,104,23,0,0));self.assertTrue(r['closed_FPR_maps_and_one_initialized_local_reload']);self.assertEqual(p.json.loads((p.O/'caller-source.json').read_bytes())['all_raw_function_bodies_and_bindings_fixed'],82);self.assertEqual(p.json.loads((p.O/'image-qualification.json').read_bytes())['exclusions'],0)
 def test_02_guest_native_ABI_full_caller_helpers_and_boundaries(self):
  guest.main();native.main();abi.main();callers.main();boundaries.main();self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],22512);self.assertEqual(p.json.loads((p.O/'native.json').read_bytes())['executions'],11256);self.assertEqual(p.json.loads((p.O/'callers.json').read_bytes())['guest_executions'],10080);self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['GNU_links'],25)
if __name__=='__main__':unittest.main()
