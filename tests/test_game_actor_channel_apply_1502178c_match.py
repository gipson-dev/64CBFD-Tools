"""Actor channels: literal words, full owner/callers, native ABI and complete image."""
import json,unittest
from tools.experiments import game_actor_channel_apply_1502178c_match as context
class ActorChannelApplyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_source_profiles_symbolic_FP_and264_guards(self):
        self.receipt('static-controls');row=self.receipt('normalization-v32');self.assertEqual((row['raw_words'],row['frame'],row['guard_rows']),(395,232,264))
    def test_02_actual_SDK26_pins_and_explicit_cached58_controls(self):
        row=self.receipt('owner-sdk-final-v31');self.assertEqual((row['fresh_actual_complete_owner_positive_compiles'],row['reused_negative_rejects']),(2,58))
    def test_03_three_secondary_owners_all65_functions_and_objects_fixed(self):
        self.assertEqual(sum(r['functions']for r in self.receipt('caller-owners-v20')['owners']),65)
    def test_04_both_padders56_neighbors16_links530_rejections(self):
        row=self.receipt('objects-v33');self.assertEqual((row['unchanged_neighbors'],row['GNU_rebased_links'],row['stale_expected_and_binding_rejections']),(56,16,530))
    def test_05_guest152_cases485_cuts198_private_aliases(self):
        self.assertEqual(self.receipt('model-v29')['cases'],152);row=self.receipt('literal-v37');self.assertEqual((row['fired_actual_access_cuts'],row['private_descriptor_value_and_gate_aliases']),(485,198))
    def test_06_thirteen_original_call_windows_and_real34_word_wrapper(self):
        self.assertEqual(self.receipt('callers-v36')['runs'],468);self.assertEqual(self.receipt('bridge-v38')['complete_original_wrapper_words'],34)
    def test_07_native78_vectors702_calls9_controls_four_TUs(self):
        row=self.receipt('native-v41');self.assertEqual((row['vectors'],row['total_calls'],len(row['effective_defined_C_controls'])),(78,702,9));self.assertEqual(context.sha(context.O/'native-vectors-v41.bin'),context.MANIFEST['native_vectors_SHA256'])
    def test_08_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
