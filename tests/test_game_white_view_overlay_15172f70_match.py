"""Natural white overlay: ordered conversions, actual caller and complete image."""
import json,unittest
from tools.experiments import game_white_view_overlay_15172f70_match as context
class WhiteViewOverlayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        r=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(r['passed']);return r
    def test_01_unmodified219_word_C_zero_frame_and_alignment(self):
        r=self.receipt('selected-source-v7');self.assertEqual((r['raw_words'],r['slot_words'],r['frame'],r['direct_words'],r['guards']),(219,220,0,219,0));self.receipt('static-controls')
    def test_02_whole_SDK_layout_pointer_API_and34_rejections(self):
        r=self.receipt('owner-sdk-v9');self.assertEqual((r['SDK_pins'],r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(11,2,22,12))
    def test_03_whole_owner_both_padders_and16_exact_address_links(self):
        r=self.receipt('objects-v10');self.assertEqual((r['whole_owner_functions'],r['unchanged_neighbors'],r['GNU_exact_callback_VA_links'],r['guard_rows_added'],len(r['effective_object_controls'])),(1,0,16,0,10));self.assertTrue(r['raw_original_unbound_payload_and_relocations_literal_equal'])
    def test_04_independent1571_cases_and215_reachable_words(self):
        r=self.receipt('model-v8');self.assertEqual((r['cases'],r['runs'],r['wire_bytes'],r['original_instructions_visited'],r['defined_native_domain_cases']),(1571,3142,293,215,486));self.assertEqual(r['unreachable_duplicate_conversion_indices'],[97,135,172,207]);self.assertTrue(r['FCSR_restored'])
    def test_05_scoped_caller_type_repair_and_authentic_return_forwarding(self):
        r=self.receipt('caller-owner-v11');self.assertEqual(r['complete_caller_owner_functions'],16);self.assertTrue(r['baseline_and_selected_complete_padded_owner_canonical_byte_identical']);c=self.receipt('callers-v12');self.assertEqual((c['cases'],c['original_raw_fitted_runs'],len(c['effective_actual_delay_controls'])),(64,192,2));self.receipt('caller-inventory-v22');self.receipt('extra-references-v22b')
    def test_06_literal660_access_cuts_and111_binary_aliases(self):
        r=self.receipt('literal-v13');self.assertEqual((r['fired_actual_memory_access_cuts'],r['binary_alias_cases'],r['retail_reachable_instructions_visited']),(660,111,215));self.assertTrue(r['required_post_word0_pointer_reload_control_effective'])
    def test_07_native4374_typed_calls_and10_defined_controls(self):
        r=self.receipt('native-v14');self.assertEqual((r['cases'],r['total_root_calls'],r['translation_units'],len(r['defined_C_negative_controls'])),(486,4374,4,10));self.assertTrue(r['all293_wire_bytes_return_and_canaries_equal']);self.assertTrue(r['all256_alpha_bytes'])
    def test_08_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
