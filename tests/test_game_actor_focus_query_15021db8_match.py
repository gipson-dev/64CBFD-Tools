"""Focus query: full source, literal caller, native ABI and complete image."""
import json,unittest
from tools.experiments import game_actor_focus_query_15021db8_match as context
class ActorFocusQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_source_profiles_symbolic_FP_and130_guards(self):
        self.receipt('static-controls');row=self.receipt('normalization-v16');self.assertEqual((row['raw_words'],row['frame'],row['guard_rows']),(155,8,130));self.receipt('proof-v15')
    def test_02_actual_SDK20_pins_and_explicit_cached46_controls(self):
        row=self.receipt('owner-sdk-final-v30');self.assertEqual((row['fresh_actual_complete_owner_positive_compiles'],row['reused_negative_rejects']),(2,46))
    def test_03_both_padders56_neighbors16_links262_rejections(self):
        row=self.receipt('objects-v17');self.assertEqual((row['unchanged_neighbors'],row['GNU_rebased_links'],row['stale_expected_and_binding_rejections']),(56,16,262))
    def test_04_guest188_cases_all_public_bytes_return_ordered_writes(self):
        self.assertEqual(self.receipt('model-v14')['cases'],188)
    def test_05_literal124_access_cuts260_private_aliases(self):
        row=self.receipt('literal-v20');self.assertEqual((row['fired_actual_access_cuts'],row['binary_private_output_and_gate_aliases']),(124,260))
    def test_06_authentic_six_argument_caller_and_actual_return_branch(self):
        row=self.receipt('callers-v19');self.assertEqual((row['cases'],row['runs'],row['authentic_window_words']),(36,108,28))
    def test_07_native63_vectors567_calls6_controls_three_TUs(self):
        row=self.receipt('native-v18');self.assertEqual((row['vectors'],row['total_calls'],len(row['effective_defined_C_controls'])),(63,567,6));self.assertEqual(context.sha(context.O/'native-vectors-v18.bin'),context.MANIFEST['native_vectors_SHA256'])
    def test_08_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
