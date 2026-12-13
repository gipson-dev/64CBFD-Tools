"""Path coordinates: real caller/setter, typed native ABI and whole image."""
import json,unittest
from tools.experiments import game_path_coordinate_transform_15022ba4_match as context
class PathCoordinateTransformTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_source_symbolic_coordinates_and_guarded_scheduling(self):
        row=self.receipt('normalization-v29');self.assertEqual((row['raw_words'],row['retail_words'],row['frame'],row['guard_rows'],row['insertions']),(418,432,184,387,14));self.receipt('proof-v24');self.receipt('static-controls')
    def test_02_actual23_SDK_pins_and_explicit_cached54_rejections(self):
        row=self.receipt('owner-sdk-final-v46');self.assertEqual((row['fresh_actual_complete_owner_positive_compiles'],row['reused_negative_rejects']),(2,54))
    def test_03_both_padders_neighbors_links_and_insertion_controls(self):
        row=self.receipt('objects-v31');self.assertEqual((row['unchanged_neighbors'],row['GNU_rebased_links'],row['stale_expected_and_binding_rejections'],row['effective_insertion_controls'],row['extra_insertion_slot_overflow_rejections']),(56,16,776,56,2))
    def test_04_guest272_paths_and_all256_unsigned_count_bytes(self):
        row=self.receipt('model-v23');self.assertEqual((row['cases'],row['retail_words_visited']),(272,432));self.assertEqual(self.receipt('width-v26')['runs'],512)
    def test_05_authentic_caller_argument_delay_and_count_branch(self):
        row=self.receipt('callers-v37');self.assertEqual((row['cases'],row['runs'],row['authentic_window_words'],row['complete_parent_words']),(48,144,5,473))
    def test_06_literal_access_cuts_and_binary_only_private_aliases(self):
        row=self.receipt('literal-v34');self.assertEqual((row['fired_actual_access_cuts'],row['binary_private_table_and_track_aliases']),(675,224))
    def test_07_native96_vectors864_calls_four_TUs_and6_controls(self):
        row=self.receipt('native-v32');self.assertEqual((row['vectors'],row['total_calls'],row['actual_SDK32_root_caller_setter_driver_translation_units'],len(row['effective_defined_C_controls'])),(96,864,4,6));self.assertEqual(context.sha(context.O/'native-vectors-v32.bin'),context.MANIFEST['native_vectors_SHA256'])
    def test_08_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
