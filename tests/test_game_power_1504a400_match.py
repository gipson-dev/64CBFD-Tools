import json,unittest
from tools.experiments import game_power_1504a400_packet as p,game_power_1504a400_owner as owner,game_power_1504a400_link as link,game_power_1504a400_image as image,game_power_1504a400_rebases as rebases
from tools.tests import game_power_1504a400_guest as guest,game_power_1504a400_caller as caller,game_power_1504a400_native as native
class PowerTests(unittest.TestCase):
 def test_01_actual_owner_Make_and_strict_ELF(self):
  owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_independent_guest_original_caller_and_helpers(self):
  guest.main();caller.main();self.assertEqual(json.loads((p.OUT/'replay-guest.json').read_bytes())['finite_cases'],488)
 def test_03_SDK32_actual_C_and_effective_controls(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],1464)
 def test_04_independent_GNU_entry_and_helper_rebases(self):
  rebases.main();self.assertEqual(json.loads((p.OUT/'replay-rebases.json').read_bytes())['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
