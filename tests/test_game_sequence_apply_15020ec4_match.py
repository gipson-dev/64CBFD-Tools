"""Two-pass channel effects: original bits, aliases, SDK32 and strict complete image."""
import json,unittest
from tools.experiments import game_sequence_apply_15020ec4_match as context
class SequenceApplyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_source_profiles_symbolic_FP_and416_guards(self):
        self.receipt('static-controls');row=self.receipt('normalization-v20');self.assertEqual((row['raw_words'],row['frame'],row['guard_rows']),(562,200,416))
    def test_02_SDK23_pins52_rejections(self):
        row=self.receipt('owner-sdk-v10');self.assertEqual(row['wrong_pin_hard_rejects']+row['wrong_interface_hard_rejects'],52)
    def test_03_secondary_owner_all16_payloads_and_padded_object_fixed(self):self.assertEqual(self.receipt('caller-owner-v13')['functions'],16)
    def test_04_both_padders56_neighbors16_links834_rejections(self):
        row=self.receipt('objects-v21');self.assertEqual((row['unchanged_neighbors'],row['GNU_rebased_links'],row['stale_expected_and_binding_rejections']),(56,16,834))
    def test_05_guest352_cases360_cuts224_private_aliases(self):
        self.assertEqual(self.receipt('model-v17')['cases'],352);row=self.receipt('literal-v23');self.assertEqual((row['fired_actual_access_cuts'],row['private_descriptor_value_and_two_gate_aliases']),(360,224))
    def test_06_four_original_parent_windows156_cases468_runs(self):self.assertEqual(self.receipt('callers-v22')['runs'],468)
    def test_07_native85_vectors765_calls8_controls(self):
        row=self.receipt('native-v25');self.assertEqual((row['vectors'],row['total_calls'],len(row['effective_defined_C_controls'])),(85,765,8));self.assertEqual(context.sha(context.O/'native-vectors-v25.bin'),context.MANIFEST['native_vectors_SHA256'])
    def test_08_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
