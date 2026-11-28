"""Byte preset selector: full owner, two consumers, tables, ABI and faults."""
import unittest
from tools.experiments import game_preset_pointer_selector_1519003c_match as objects
from tools.experiments import game_preset_pointer_selector_1519003c_make as make
from tools.experiments import game_preset_pointer_selector_1519003c_image as image
from tools.experiments import game_preset_pointer_selector_1519003c_rebases as rebases
from tools.tests import game_preset_pointer_selector_1519003c_native as native
from tools.tests import game_preset_pointer_selector_1519003c_guest as guest
from tools.tests import game_preset_pointer_selector_1519003c_callers as callers
class PresetPointerSelectorTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['new_guards'],q['raw_and_padded_neighbors'],q['compiler_jump_table_entries']),(120,0,60,145));self.assertTrue(q['raw_bound_words_exact']);self.assertTrue(q['both_before_objects_equal_frozen']);self.assertTrue(q['both_complete_padders_equal']);self.assertEqual(q['generic_original_aliases_restored'],58)
  self.assertEqual(make.main()['commands'],3);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(701,0))
 def test_02_native_SDK32_all_types_and_typed_aliases(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(2048,3,6));self.assertTrue(q['all12_record_bytes_and_output_word_checked']);self.assertTrue(q['exact_pointer_identity_checked'])
 def test_03_guest_all_words_tables_and_precise_faults(self):
  q=guest.main();self.assertEqual((q['cases'],q['executions'],q['reachable_words'],q['access_fault_quadruples']),(4704,18816,120,657));self.assertEqual(q['unreachable_word_indices'],[]);self.assertTrue(q['literal_complete_normal_states_equal']);self.assertTrue(q['literal_fault_prefix_states_equal'])
 def test_04_both_original_pointer_and_count_consumers(self):
  q=callers.main();self.assertEqual((q['actual_window_words_executed'],q['connected_executions'],q['child_words_executed'],len(q['effective_pointer_and_count_controls'])),(61,7248,120,4));self.assertTrue(q['pointer_and_count_consumed']);self.assertEqual(q['ABI'],'u8 *(u8 *record, s32 *count)');self.assertFalse(q['complete_parents_qualified'])
 def test_05_GNU_rebases_and_strict_image_rejections(self):
  q=rebases.main();self.assertEqual((q['GNU_links'],q['table_R_MIPS_32_entries_per_link'],len(q['strict_image_rejected_controls'])),(16,145,9));self.assertTrue(q['all120_words_and42_external_bindings_exact']);self.assertEqual(q['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
