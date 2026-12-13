"""Natural particle packet, actual helpers/caller and complete image."""
import json,unittest
from tools.experiments import game_particle_preset_150b648c_match as context
class ParticlePresetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        r=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(r['passed']);return r
    def test_01_unmodified148_word_C_and112_frame(self):
        r=self.receipt('selected-source-v11');self.assertEqual((r['raw_words'],r['slot_words'],r['frame'],r['direct_words'],r['guards']),(148,148,112,148,0));self.receipt('static-controls')
    def test_02_whole_SDK_packet_count_row_and54_rejections(self):
        r=self.receipt('owner-sdk-v14');self.assertEqual((r['SDK_pins'],r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(19,2,38,16))
    def test_03_both_whole_owner_padders_and16_exact_address_links(self):
        r=self.receipt('objects-v15b');self.assertEqual((r['whole_owner_functions'],r['unchanged_raw_and_padded_neighbors'],r['GNU_exact_root_VA_links'],r['guard_rows_added'],len(r['effective_object_controls'])),(12,11,16,0,40));self.assertTrue(r['raw_original_unbound_payload_and_all_relocations_literal_equal'])
    def test_04_independent2176_cases_and_all148_words(self):
        r=self.receipt('model-v13');self.assertEqual((r['cases'],r['runs'],r['wire_bytes'],r['defined_native_domain_cases']),(2176,4352,3524,1164));self.assertTrue(r['all148_root_words_visited']);self.assertTrue(r['actual_original_angle27_and_direction40_helpers_connected']);self.receipt('interface-v12')
    def test_05_actual256_event_byte_caller_and_return_epilogue(self):
        r=self.receipt('callers-v16');self.assertEqual((r['cases'],r['original_raw_fitted_runs'],r['authentic_window_words'],r['authentic_original_epilogue_words'],len(r['effective_actual_delay_controls'])),(256,768,4,6,3));self.receipt('caller-inventory-v22');self.receipt('extra-references-v22b')
    def test_06_literal744_access_cuts_and174_binary_aliases(self):
        r=self.receipt('literal-v17');self.assertEqual((r['fired_actual_memory_access_cuts'],r['binary_alias_cases']),(744,174));self.assertTrue(r['all148_root_words_visited']);self.assertTrue(r['actual_first_access_address_and_wrong_frame_controls_effective'])
    def test_07_native10476_typed_calls_and10_defined_controls(self):
        r=self.receipt('native-v18');self.assertEqual((r['vectors'],r['positive_typed_calls'],r['typed_translation_units'],len(r['defined_C_controls'])),(1164,10476,4,10));self.assertFalse(r['vector_generation_explicitly_reused_under_recorded_hash']);self.assertTrue(r['all3524_observed_bytes_plus148_transcript_bytes_equal'])
    def test_08_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
