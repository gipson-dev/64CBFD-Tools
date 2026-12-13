"""Sequence sound: actual indirect ABI, typed native C and exact complete image."""
import json,unittest
from tools.experiments import game_sequence_sound_callback_150238d8_match as context
class SequenceSoundCallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_source_expressions_and_guarded_scheduling(self):
        row=self.receipt('normalization-v10');self.assertEqual((row['raw_words'],row['retail_words'],row['frame'],row['guard_rows'],row['insertions']),(181,182,24,58,1));self.receipt('proof-v8');self.receipt('static-controls')
    def test_02_actual16_SDK_pins_and40_hard_rejections(self):
        row=self.receipt('owner-sdk-v23');self.assertEqual((row['quiet_positive_compiles'],row['wrong_pin_hard_rejects'],row['wrong_interface_hard_rejects']),(2,32,8))
    def test_03_both_padders_alias_metadata_and_relocations(self):
        row=self.receipt('objects-v14');self.assertEqual((row['unchanged_neighbors'],row['GNU_rebased_links'],row['stale_expected_and_binding_rejections'],row['effective_insertion_controls'],row['generic_missing_original_jump_data_aliases']),(10,16,118,4,82));self.assertTrue(row['actual_generated_recipe_retains_every_alias_exactly'])
    def test_04_guest143_paths_and179_reachable_original_words(self):
        row=self.receipt('model-v7');self.assertEqual((row['cases'],row['runs']),(143,286));self.assertEqual(self.receipt('normalization-v10')['retail_words_visited'],179)
    def test_05_authentic_indirect_dispatch_and_registration(self):
        row=self.receipt('callers-v17');self.assertEqual((row['cases'],row['runs'],row['actual_dispatcher_window_words'],row['registration_window_words'],row['constructor_field_store_window_words']),(48,144,17,11,26));self.receipt('caller-inventory-v21')
    def test_06_literal_access_cuts_and_binary_private_aliases(self):
        row=self.receipt('literal-v20');self.assertEqual((row['fired_actual_access_cuts'],row['binary_private_record_state_volume_sound_table_aliases']),(325,160))
    def test_07_native70_vectors630_calls_and7_controls(self):
        row=self.receipt('native-v24');self.assertEqual((row['vectors'],row['total_calls'],row['actual_SDK32_root_caller_driver_translation_units'],len(row['effective_defined_C_controls'])),(70,630,3,7));self.assertEqual(context.sha(context.O/'native-vectors-v24.bin'),context.MANIFEST['native_vectors_SHA256'])
    def test_08_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
