"""Projected actor sprite: authentic caller, defined C, padders and whole image."""
import json,unittest
from tools.experiments import game_projected_actor_sprite_1502c408_match as context
class ProjectedActorSpriteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_qualified_allocation_private_spills_and_IEEE_trees(self):
        r=self.receipt('normalization-v16');self.assertEqual((r['raw_words'],r['retail_words'],r['frame'],r['guard_rows'],r['insertions'],r['omissions']),(118,128,128,79,12,2));self.assertEqual(r['net_additional_private_spill_memory_accesses'],10);self.receipt('proof-v13');self.receipt('static-controls')
    def test_02_actual_SDK32_layout_and_typed_API(self):
        r=self.receipt('owner-sdk-v11');self.assertEqual((r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(2,86,16))
    def test_03_both_padders_neighbors_and_true_offset_rebases(self):
        r=self.receipt('objects-v17');self.assertEqual((r['unchanged_neighbors'],r['GNU_rebased_links'],r['stale_expected_and_binding_rejections'],r['effective_insertion_controls'],r['generic_missing_original_jump_data_aliases']),(37,16,160,48,11));self.assertTrue(r['actual_generated_recipe_retains_every_alias_exactly'])
    def test_04_width_definition_frame_and_five_original_helpers(self):
        r=self.receipt('model-v10');self.assertEqual((r['cases'],r['runs'],r['retail_words_visited']),(277,554,126));self.assertTrue(r['five_actual_original_helpers_connected'])
    def test_05_authentic_return_consuming_caller(self):
        r=self.receipt('callers-v19');self.assertEqual((r['cases'],r['runs']),(126,378));self.assertTrue(r['root_return_V0_forwarded_to_parent_S2']);self.receipt('caller-inventory-v22');self.receipt('extra-references-v22b')
    def test_06_literal_access_cuts_and_private_aliases(self):
        r=self.receipt('literal-v18');self.assertEqual((r['fired_actual_instruction_memory_access_cuts'],r['binary_private_cursor_table_aliases'],r['retail_words_visited_across_literal_cases']),(724,112,128))
    def test_07_native277_vectors2493_calls_and11_controls(self):
        r=self.receipt('native-v20');self.assertEqual((r['vectors'],r['total_root_calls'],r['translation_units'],len(r['defined_C_negative_controls'])),(277,2493,4,11));self.assertTrue(r['shared_readonly_vector_no_embedding']);self.assertEqual(r['fixture_seeds_only_originally_indeterminate_packet_bytes'],[11,12,14,15])
    def test_08_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
