"""Cached actor order: whole owner, authentic caller, defined C and complete image."""
import json,unittest
from tools.experiments import game_actor_dependency_order_1502bee4_match as context
class ActorDependencyOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_guarded_allocation_alias_and_shift_normalization(self):
        r=self.receipt('normalization-v17');self.assertEqual((r['raw_words'],r['retail_words'],r['frame'],r['guard_rows'],r['insertions']),(175,176,136,88,1));self.assertTrue(r['compiler_maxDepth_spill_SP120_original_SP52_explicitly_different']);self.receipt('proof-v14');self.receipt('static-controls')
    def test_02_actual_SDK32_pins_and_API_rejections(self):
        r=self.receipt('owner-sdk-v12');self.assertEqual((r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(2,40,8))
    def test_03_both_padders_all_neighbors_and_relocation_carries(self):
        r=self.receipt('objects-v19');self.assertEqual((r['unchanged_neighbors'],r['GNU_rebased_links'],r['stale_expected_and_binding_rejections'],r['effective_insertion_controls'],r['generic_missing_original_jump_data_aliases']),(37,16,178,4,11));self.assertTrue(r['actual_generated_recipe_retains_every_alias_exactly'])
    def test_04_all_mask_bytes_and_all_original_instructions(self):
        r=self.receipt('model-v9');self.assertEqual((r['cases'],r['runs'],r['retail_words_visited']),(54,108,176));self.assertTrue(r['all256_maskId_bytes_tested'])
    def test_05_authentic_discarding_call_site(self):
        r=self.receipt('callers-v21');self.assertEqual((r['cases'],r['runs']),(108,324));self.receipt('caller-inventory-v22');self.receipt('extra-references-v22b')
    def test_06_literal_access_cuts_and_binary_private_aliases(self):
        r=self.receipt('literal-v20');self.assertEqual((r['fired_actual_access_cuts'],r['binary_actor_table_mask_start_final_enable_private_aliases']),(4872,280))
    def test_07_native55_vectors495_calls_and11_defined_controls(self):
        r=self.receipt('native-v16');self.assertEqual((r['vectors'],r['total_root_calls'],r['actual_SDK32_root_caller_providers_driver_translation_units'],len(r['defined_C_negative_controls'])),(55,495,4,11));self.assertTrue(r['shared_vector_loaded_read_only_with_i386_syscalls'])
    def test_08_complete_zero_exclusion_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
