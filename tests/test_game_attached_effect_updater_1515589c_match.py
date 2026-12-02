import unittest
from tools.experiments import game_attached_effect_updater_1515589c_packet as p,game_attached_effect_updater_1515589c_block as block,game_attached_effect_updater_1515589c_abi as abi,game_attached_effect_updater_1515589c_owner as owner,game_attached_effect_updater_1515589c_actual as actual,game_attached_effect_updater_1515589c_rebases as rebases,game_attached_effect_updater_1515589c_image as image
from tools.tests import game_attached_effect_updater_1515589c_guest as guest,game_attached_effect_updater_1515589c_native as native,game_attached_effect_updater_1515589c_connected as connected
class AttachedEffectRendererTests(unittest.TestCase):
 def test_01_ABI_semantics_native_and_connected_helpers(self):
  p.prepare();self.assertEqual(abi.main()['resource_type'],80);self.assertEqual(block.main()['guard_rows'],16)
  self.assertEqual(guest.main()['executions'],8112);self.assertEqual(native.main()['executions'],6084);self.assertEqual(connected.main()['executions'],2180)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],16);self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
