"""Complete segment callback, certified store order and full image."""
import json,unittest
from tools.experiments import game_segment_emitter_150b6110_match as context
class SegmentEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        r=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(r['passed']);return r
    def test_01_complete208_words200_frame_and_two_store_certificate(self):
        r=self.receipt('selected-source-v28');self.assertEqual((r['raw_words'],r['slot_words'],r['frame'],r['direct_words'],r['guards']),(208,208,200,195,13));self.receipt('schedule-v41');self.receipt('static-controls')
    def test_02_actual_SDK24_pins_and64_hard_rejections(self):
        r=self.receipt('owner-sdk-v43b');self.assertEqual((r['SDK_pins'],r['quiet_positive_compiles'],r['wrong_pin_hard_rejects'],r['wrong_API_hard_rejects']),(24,2,48,16))
    def test_03_both_whole_padders_and16_GNU_links_and54_controls(self):
        r=self.receipt('objects-v44');self.assertEqual((r['whole_owner_functions'],r['unchanged_raw_and_padded_neighbors'],r['GNU_exact_root_VA_links'],r['guard_rows_added'],len(r['effective_object_controls'])),(12,11,16,13,28));self.assertEqual(self.receipt('guard-controls-v55b')['effective_stale_expected_word_controls'],26)
    def test_04_independent1345_cases_and_all_reachable_words(self):
        r=self.receipt('model-v42b');self.assertEqual((r['cases'],r['runs'],r['visited_root_words']),(1345,2690,200));self.receipt('interface-v36');self.assertEqual(len(self.receipt('callers-literal-v46b')['statically_proven_dead_words']),8)
    def test_05_actual_slot70_dispatch_and_original_epilogue(self):
        r=self.receipt('callers-literal-v46b');self.assertEqual((r['original_dispatcher_words'],r['actual_slot70_call_cases'],r['caller_runs'],r['static_controls']),(45,36,108,3));self.receipt('inventory-v55')
    def test_06_literal1064_memory_cuts_and60_binary_aliases(self):
        r=self.receipt('callers-literal-v46b');self.assertEqual((r['fired_fitted_original_literal_memory_cuts'],r['alias_cases']),(1064,60));self.assertTrue(r['original_fitted_full_GP_FP_RAM_trace_calls_private_homes_and_attempted_access_equal'])
    def test_07_native10593_calls_and6_compiled_effective_controls(self):
        r=self.receipt('native-v45d');self.assertEqual((r['vectors'],r['positive_typed_calls'],r['translation_units'],len(r['controls'])),(1177,10593,4,6));self.assertTrue(r['all_vectors_fresh_after_disjoint_actor_and_equality_fixture_correction']);self.assertTrue(r['all276_observed_bytes_and5124_transcript_bytes_equal']);self.assertTrue(r['record_pointer_token_requires_actual_object_identity']);self.assertEqual([c['exit']for c in r['codec_control']],[0,4])
    def test_08_complete_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
