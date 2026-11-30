import json,unittest
from tools.experiments import game_vm_oscillator_150ae2a0_packet as p,game_vm_oscillator_150ae2a0_owner as owner,game_vm_oscillator_150ae2a0_make as make,game_vm_oscillator_150ae2a0_link as link,game_vm_oscillator_150ae2a0_image as image,game_vm_oscillator_150ae2a0_rebases as rebases
from tools.tests import game_vm_oscillator_150ae2a0_guest as guest,game_vm_oscillator_150ae2a0_unwind as unwind,game_vm_oscillator_150ae2a0_connected as connected,game_vm_oscillator_150ae2a0_native as native
class VMOscillatorTests(unittest.TestCase):
 def test_01_independent_owners_actual_Make_and_complete_ELF(self):
  p.prepare();owner.main();make.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_caller_nonlocal_unwind_and_original_wrap(self):
  guest.main();unwind.main();connected.main();self.assertEqual(json.loads((p.OUT/'replay-unwind-guest.json').read_bytes())['executions'],768)
 def test_03_typed_SDK32_and_effective_controls(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],2178)
 def test_04_GNU_relocation_seams(self):
  rebases.main();self.assertEqual(json.loads((p.OUT/'replay-rebases.json').read_bytes())['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
