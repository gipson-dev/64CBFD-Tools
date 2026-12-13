"""Direct C orientation matrix: actual ABI, arithmetic, state cuts and whole image."""
import json,unittest
from tools.experiments import game_orientation_matrix_150440a0_match as context
class OrientationMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_unmodified135_word_C_frame72_and_real_sqrt_ABI(self):
        r=self.receipt('selected-source-v7');self.assertEqual((r['raw_words'],r['frame'],r['direct_words']),(135,72,135));self.receipt('interface-v5');self.receipt('static-controls')
    def test_02_whole_owner_SDK_types_and34_rejections(self):
        r=self.receipt('owner-sdk-v7');self.assertEqual((r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(2,18,16))
    def test_03_both_padders_entire_owner_ROM_and_rebased_links(self):
        r=self.receipt('objects-v10');self.assertEqual((r['whole_owner_functions'],r['unchanged_neighbors'],r['GNU_rebased_links'],r['guard_rows_added'],len(r['effective_object_controls'])),(6,5,16,0,12));self.assertTrue(r['guard_manifest_unchanged'])
    def test_04_independent3335_matrix_cases_and_signed_zeros(self):
        r=self.receipt('model-v8');self.assertEqual((r['cases'],r['runs'],r['original_words_visited']),(3335,6670,135));self.assertTrue(r['all3072_nondegenerate_axis_signed_zero_patterns'])
    def test_05_three_authentic_caller_windows(self):
        r=self.receipt('callers-v13');self.assertEqual((r['cases'],r['original_raw_fitted_runs'],len(r['effective_delay_argument_controls'])),(144,432,3));self.receipt('caller-inventory-v22');self.receipt('extra-references-v22b')
    def test_06_literal440_cuts_and62_binary_aliases(self):
        r=self.receipt('literal-v12');self.assertEqual((r['fired_actual_memory_access_cuts'],r['binary_private_stack_aliases']),(440,62));self.assertTrue(r['effective_first_access_wrong_frame_control'])
    def test_07_native30015_calls_and7_defined_controls(self):
        r=self.receipt('native-v14');self.assertEqual((r['cases'],r['total_root_calls'],r['translation_units'],len(r['defined_C_negative_controls'])),(3335,30015,4,7));self.assertTrue(r['complete_object_byte_spans_used'])
    def test_08_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
