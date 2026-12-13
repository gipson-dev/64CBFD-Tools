"""Menu callback: typed ABI, independent values, actual callers and full image."""
import json,unittest
from tools.experiments import game_menu_frame_opacity_150b6e3c_match as context
class MenuFrameOpacityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        r=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(r['passed']);return r
    def test_01_semantic_C_and_checked_zero_frame_normalization(self):
        r=self.receipt('normalization-v23');self.assertEqual((r['raw_words'],r['retail_words'],r['raw_frame'],r['retail_frame'],r['guard_rows'],r['raw_words_unmodified'],r['insertions'],r['omissions']),(152,152,0,0,114,38,0,0));self.receipt('static-controls')
    def test_02_actual_SDK32_layout_and_void_pointer_API(self):
        r=self.receipt('owner-sdk-v18');self.assertEqual((r['SDK_pins'],r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(16,2,32,12));self.assertEqual(r['root_API'],'void(void *)')
    def test_03_both_padders_guards_aliases_and_exact_address_rebases(self):
        r=self.receipt('objects-v24');self.assertEqual((r['unchanged_neighbors'],r['GNU_rebased_links'],r['expected_word_and_binding_rejections'],r['actual_generated_aliases_preserved'],r['generic_missing_aliases']),(20,20,230,10,10));a=self.receipt('link-addresses-v24b');self.assertEqual(a['fresh_exact_callback_VMA_links'],20);self.assertEqual(a['callback_VA'],'0x150B6E3C')
    def test_04_independent_values_and39_symbolic_memory_paths(self):
        r=self.receipt('model-v17');self.assertEqual((r['cases'],r['runs'],r['original_instructions_visited']),(11378,22756,149));self.assertEqual(r['unreachable_duplicate_subtraction_indices'],[22,84,139]);p=self.receipt('proof-v22');self.assertEqual(p['distinct_original_control_paths'],39);self.assertEqual(len(p['effective_controls']),5)
    def test_05_four_authentic_registry_caller_windows(self):
        r=self.receipt('callers-v19');self.assertEqual((r['total_cases'],r['original_raw_fitted_runs'],len(r['effective_actual_delay_argument_controls'])),(264,792,4));self.assertEqual(len(r['caller_windows']),4);self.receipt('interface-v11');self.receipt('caller-inventory-v22');self.receipt('extra-references-v22b')
    def test_06_literal_actual_access_cuts_and74_binary_aliases(self):
        r=self.receipt('literal-v21');self.assertEqual((r['fired_actual_memory_access_cuts'],r['binary_alias_cases'],r['binary_stack_aliases'],r['binary_global_tick_aliases'],r['binary_asset_aliases'],r['retail_reachable_instructions_visited']),(418,74,36,26,12,149));self.assertTrue(r['effective_first_access_address_mutation_control'])
    def test_07_native102402_calls_and12_defined_controls(self):
        r=self.receipt('native-v20');self.assertEqual((r['cases'],r['total_root_calls'],r['translation_units'],len(r['defined_C_negative_controls'])),(11378,102402,4,12));self.assertTrue(r['complete_object_byte_spans_used']);self.assertTrue(r['all276_wire_bytes_and_canaries_equal'])
    def test_08_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
