"""Typed resource recovery, literal caller, guarded image and binding seams."""
import unittest
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as packet, game_resource_slot_initializer_1500ac14_objects as objects, game_resource_slot_initializer_1500ac14_match as match, game_resource_slot_initializer_1500ac14_make as make, game_resource_slot_initializer_1500ac14_image as image, game_resource_slot_initializer_1500ac14_rebases as rebases
from tools.tests import game_resource_slot_initializer_1500ac14_native as native, game_resource_slot_initializer_1500ac14_provider as provider, game_resource_slot_initializer_1500ac14_guest as guest, game_resource_slot_initializer_1500ac14_division as division, game_resource_slot_initializer_1500ac14_callers as callers
class ResourceSlotTests(unittest.TestCase):
 def test_01_frozen_header_closure_and_original_GNU_link(self):
  q=packet.header_receipt();self.assertEqual(q['header_owners'],206);self.assertTrue(q['no_exclusions']);self.assertEqual(len(objects.original()),92);print(q,flush=True)
 def test_02_native_complete_bytes_and_actual_provider_ABI(self):
  native.main();provider.main()
 def test_03_original_raw_guest_fault_prefixes_and_DIVU_expressions(self):
  guest.main();division.main()
 def test_04_complete_original_caller_and_typed_source_owner(self):
  callers.main()
 def test_05_both_padders_actual_Make_and_independent_full_image(self):
  match.main();make.main();image.main()
 def test_06_actual_GNU_rebases_and_fail_closed_guards(self):
  rebases.main()
if __name__=='__main__':unittest.main()
