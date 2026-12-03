"""Fresh full-target qualification in each pinned tools-root replay."""
import unittest
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from tools.experiments import game_composite_record_preset_150f0a24_objects as objects
from tools.experiments import game_composite_record_preset_150f0a24_proof as proof
from tools.experiments import game_composite_record_preset_150f0a24_image as image
from tools.tests import game_composite_record_preset_150f0a24_guest as guest
from tools.tests import game_composite_record_preset_150f0a24_native as native
from tools.tests import game_composite_record_preset_150f0a24_abi as abi
from tools.tests import game_composite_record_preset_150f0a24_boundaries as boundaries
from tools.tests import game_composite_record_preset_150f0a24_contracts as contracts
class CompositeAttachmentPresetTests(unittest.TestCase):
 def test_01_complete_owner_proof_Make_and_image(self):
  p.fresh_owners();proof.main();objects.main();image.main()
  report=p.json.loads((p.O/'objects.json').read_text());self.assertEqual((report['words'],report['frame'],report['guards'],report['unchanged_neighbors']),(114,144,83,43))
  self.assertEqual(p.json.loads((p.O/'image-qualification.json').read_text())['exclusions'],0)
 def test_02_guest_native_ABI_callers_and_guard_boundaries(self):
  guest.main();native.main();abi.main();boundaries.main();contracts.main()
  self.assertEqual(p.json.loads((p.O/'guest.json').read_text())['executions'],3840)
  self.assertEqual(p.json.loads((p.O/'native.json').read_text())['executions'],2304)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_text())['GNU_links'],20)
if __name__=='__main__':unittest.main()
