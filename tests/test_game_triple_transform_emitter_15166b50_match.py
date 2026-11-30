import unittest
from tools.experiments import game_triple_transform_emitter_15166b50_owner as owner,game_triple_transform_emitter_15166b50_link as link,game_triple_transform_emitter_15166b50_image as image,game_triple_transform_emitter_15166b50_rebases as rebases,game_triple_transform_emitter_15166b50_normalization as normalization
from tools.tests import game_triple_transform_emitter_15166b50_guest as guest,game_triple_transform_emitter_15166b50_caller as caller,game_triple_transform_emitter_15166b50_native as native,game_triple_transform_emitter_15166b50_guards as guards
class TripleTransformEmitterTests(unittest.TestCase):
 def test_01_owner_actual_Make_full_image(self):
  normalization.main();owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_guest_and_all_callers(self):
  self.assertEqual(guest.main()['executions'],4656);self.assertEqual(caller.main()['executions'],96)
 def test_03_actual_C_SDK32(self):self.assertEqual(native.main()['executions'],1920)
 def test_04_actual_relocation_links(self):self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(len(guards.main()['fail_closed_controls']),8)
if __name__=='__main__':unittest.main()
