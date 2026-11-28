"""Complete classifier, retained selector, native ABI, connected wrapper and image."""
import unittest
from tools.experiments import game_preset_variant_classifier_1518fdc4_match as objects
from tools.experiments import game_preset_variant_classifier_1518fdc4_make as make
from tools.experiments import game_preset_variant_classifier_1518fdc4_image as image
from tools.experiments import game_preset_variant_classifier_1518fdc4_rebases as rebases
from tools.tests import game_preset_variant_classifier_1518fdc4_native as native
from tools.tests import game_preset_variant_classifier_1518fdc4_guest as guest
from tools.tests import game_preset_variant_classifier_1518fdc4_callers as callers
class PresetVariantClassifierTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_strict_image(self):
  q=objects.main();self.assertEqual((q['body_words'],q['new_guards'],q['raw_and_padded_other_neighbors'],q['compiler_jump_table_entries']),(158,0,59,290));self.assertTrue(q['retained_selector120_bound_words_exact']);self.assertTrue(q['both_before_objects_equal_frozen']);self.assertTrue(q['both_complete_padders_equal']);self.assertEqual(q['retail_exported_case_aliases_retained'],58)
  self.assertEqual(make.main()['commands'],3);q=image.main();self.assertTrue(q['strict_predicted_ELF_equal']);self.assertEqual((q['changed_bytes'],q['exclusions']),(479,0))
 def test_02_native_SDK32_exhaustive_byte_inputs_and_aliases(self):
  q=native.main();self.assertEqual((q['cases_per_profile'],len(q['profiles']),len(q['effective_controls'])),(1703936,3,6));self.assertTrue(q['all12_record_bytes_and_output_checked']);self.assertTrue(q['all256_variant_bytes'])
 def test_03_guest_all_words_and_literal_fault_prefixes(self):
  q=guest.main();self.assertEqual((q['cases'],q['executions'],q['reachable_words'],q['access_fault_quadruples']),(10368,41472,158,1382));self.assertEqual(q['unreachable_word_indices'],[]);self.assertTrue(q['literal_complete_normal_states_equal']);self.assertTrue(q['literal_fault_prefix_states_equal'])
 def test_04_complete_original_wrapper_and_consumed_outputs(self):
  q=callers.main();self.assertEqual((q['original_wrapper_words_executed'],q['connected_executions'],q['child_words_executed'],len(q['effective_output_and_return_controls'])),(45,14344,158,2));self.assertTrue(q['output_byte_and_boolean_consumed']);self.assertTrue(q['complete_original_wrapper_execution']);self.assertTrue(q['typed_forward_declaration_retains_wrapper_raw_body']);self.assertFalse(q['complete_earlier_parents_qualified'])
 def test_05_GNU_both_functions_all_tables_and_image_rejections(self):
  q=rebases.main();self.assertEqual((q['GNU_links'],q['table_R_MIPS_32_entries_per_link'],len(q['strict_image_rejected_controls'])),(16,290,11));self.assertTrue(q['classifier158_and_retained120_words_exact']);self.assertEqual(q['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
