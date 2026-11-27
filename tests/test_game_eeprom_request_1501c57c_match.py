"""Full EEPROM source, CFG, tables, native/guest/caller, Make and independent ELF."""
import unittest
from tools.experiments import game_eeprom_request_1501c57c_match as objects,game_eeprom_request_1501c57c_make as make,game_eeprom_request_1501c57c_image as image
from tools.tests import game_eeprom_request_1501c57c_native as native,game_eeprom_request_1501c57c_guest as guest,game_eeprom_request_1501c57c_callers as callers,game_eeprom_request_1501c57c_boundaries as boundaries
class EepromTests(unittest.TestCase):
 def test_01_complete_owner_tables_cfg_padders_Make_and_strict_image(self):
  q=objects.main();self.assertEqual((q['words'],q['slot_words'],q['guards'],q['raw_neighbors'],q['normalized_neighbors']),(106,109,16,7,7));self.assertTrue(q['all106_words_accounted']);self.assertTrue(q['both_complete_padders_equal']);self.assertEqual(q['structural_cases'],9216);self.assertEqual(make.main()['commands'],5);self.assertTrue(image.main()['strict_predicted_ELF_equal'])
 def test_02_native_actual_source_mutations_byte_domains_and_controls(self):
  q=native.main();self.assertEqual(q['cases_per_profile'],557056);self.assertEqual(len(q['profiles']),3);self.assertEqual(len(q['effective_controls']),11);self.assertTrue(q['all256_probe_low_bytes']);self.assertTrue(q['strict_aliasing_UBSan_traps_and_LTO_types'])
 def test_03_full_original_raw_and_normalized_guest(self):
  q=guest.main();self.assertEqual(q['guest_runs'],43008);self.assertEqual(q['normalized_fault_triples'],45);self.assertEqual(q['executed_words'],dict(retail=105,raw=106,generic=105,generated=105));self.assertEqual(q['retail_unreachable_words'],[46]);self.assertTrue(q['all_raw_and_normalized_complete_post_states_equal']);self.assertEqual(len(q['effective_controls']),4)
 def test_04_sole_original_caller_window_and_ignored_return(self):
  q=callers.main();self.assertEqual((q['original_parent_words_pinned'],q['caller_window_words_executed'],q['full_child_body_words'],q['connected_runs']),(278,5,106,24576));self.assertFalse(q['whole_parent_executed']);self.assertTrue(q['return_overwritten_before_use']);self.assertEqual(len(q['effective_controls']),3)
 def test_05_every_word_binding_guard_table_and_independent_rebase(self):
  q=boundaries.main();self.assertEqual((q['all_word_mutations_visible_or_rejected'],q['all_binding_mutations_visible_or_rejected'],q['all16_guard_injected_binding_rejections'],q['all16_guard_removals_visible'],q['table_payload_controls'],q['table_binding_controls'],q['GNU_links']),(212,84,32,32,14,14,20));self.assertTrue(all(v['result']=='rejected'for v in q['overflow']))
if __name__=='__main__':unittest.main()
