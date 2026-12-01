import unittest
from tools.experiments import game_paired_oscillation_constructor_15159890_block as block,game_paired_oscillation_constructor_15159890_owner as owner,game_paired_oscillation_constructor_15159890_actual as actual,game_paired_oscillation_constructor_15159890_rebases as rebases,game_paired_oscillation_constructor_15159890_image as image
from tools.tests import game_paired_oscillation_constructor_15159890_guest as guest,game_paired_oscillation_constructor_15159890_native as native
class PairedOscillationConstructorTests(unittest.TestCase):
 def test_01_symbolic_guest_and_native(self):
  self.assertEqual(block.main()['changed_words'],0)
  g=guest.main();self.assertEqual(g['executions'],512);self.assertEqual(g['original_spawn_window']['executions'],192)
  n=native.main();self.assertEqual(n['executions'],864);self.assertEqual(n['native_original_C_caller_executions'],96)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],0)
  self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
