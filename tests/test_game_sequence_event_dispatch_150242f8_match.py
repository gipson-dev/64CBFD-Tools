"""Sequence events: actual callers/helpers, typed SDK32 and complete image."""
import json,unittest
from tools.experiments import game_sequence_event_dispatch_150242f8_match as context
class SequenceEventDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_source_expressions_and_guarded_scheduling(self):
        row=self.receipt('normalization-v21b');self.assertEqual((row['raw_words'],row['retail_words'],row['frame'],row['guard_rows'],row['insertions']),(197,197,152,137,0));self.receipt('proof-v16');self.receipt('static-controls')
    def test_02_actual18_SDK_pins_and48_hard_rejections(self):
        row=self.receipt('owner-sdk-v27');self.assertEqual((row['quiet_positive_compiles'],row['wrong_pin_hard_rejects'],row['wrong_API_hard_rejects']),(2,36,12))
    def test_03_both_padders_alias_metadata_and_relocations(self):
        row=self.receipt('objects-v22');self.assertEqual((row['unchanged_neighbors'],row['GNU_rebased_links'],row['stale_expected_and_binding_rejections'],row['effective_insertion_controls'],row['generic_missing_original_jump_data_aliases']),(10,16,276,0,82));self.assertTrue(row['actual_generated_recipe_retains_every_alias_exactly'])
    def test_04_guest91_paths_and193_reachable_original_words(self):
        row=self.receipt('model-v14');self.assertEqual((row['cases'],row['runs']),(91,182));self.assertEqual(self.receipt('normalization-v21b')['retail_words_visited'],193)
    def test_05_authentic_seven_direct_call_sites(self):
        row=self.receipt('callers-v26');self.assertEqual((row['cases'],row['runs'],row['actual_direct_call_sites']),(192,576,7));self.receipt('caller-inventory-v28')
    def test_06_literal_access_cuts_and_binary_private_aliases(self):
        row=self.receipt('literal-v23');self.assertEqual((row['fired_actual_access_cuts'],row['binary_private_stream_queue_count_table_aliases']),(812,156))
    def test_07_native38_vectors342_calls_and10_controls(self):
        row=self.receipt('native-v20');self.assertEqual((row['vectors'],row['total_root_calls'],row['actual_SDK32_root_helpers_caller_driver_translation_units'],len(row['effective_defined_C_controls'])),(38,342,4,10));self.assertEqual(context.sha(context.O/'native-vectors-v20.bin'),context.MANIFEST['native_vectors_SHA256'])
    def test_08_both57_function_caller_owner_profiles(self):
        row=self.receipt('caller-owner-v12');self.assertTrue(row['all57_raw_functions_bindings_and_pools_fixed_both_actual_profiles']);self.assertTrue(row['whole_padded_caller_owner_byte_identical'])
    def test_09_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
