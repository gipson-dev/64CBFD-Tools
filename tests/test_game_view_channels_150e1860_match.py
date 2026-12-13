"""Complete channel callback, SDK ABI, original callers and complete image."""
import json,unittest
from tools.experiments import game_view_channels_150e1860_match as context
class ViewChannelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def receipt(self,name):
        row=json.loads((context.O/(name+'.json')).read_bytes());self.assertTrue(row['passed']);return row
    def test_01_complete_body_frame_schedule_and_legal_end(self):
        r=self.receipt('selected-source-v14');self.assertEqual((r['raw_words'],r['retail_slot_words'],r['frame'],r['direct_words'],r['guard_rows']),(147,148,104,131,17));self.receipt('schedule-v11')
    def test_02_actual_SDK_layout_and_function_types(self):
        r=self.receipt('owner-sdk-v18');self.assertEqual((r['SDK_layout_pins'],r['SDK_function_type_pins'],r['quiet_positive_compiles'],r['wrong_layout_hard_rejects'],r['wrong_API_hard_rejects']),(8,4,2,16,8))
    def test_03_original_substitution_both_padders_links_and_guards(self):
        r=self.receipt('objects-v14');self.assertEqual((r['GNU_exact_VA_links'],r['guard_rows'],len(r['effective_stale_guard_controls'])),(16,17,34));self.assertTrue(r['both_padders_original_substitution_equal'])
    def test_04_independent_reference_all_reachable_words_and_FCSR(self):
        r=self.receipt('model-v13');self.assertEqual((r['cases'],r['runs'],r['reachable_words']),(1712,3424,145));self.assertEqual(r['unexecuted_indices'],[94,127]);self.receipt('interface-v12')
    def test_05_actual_slot35_dispatch_and_literal_access_cuts(self):
        r=self.receipt('boundaries-v15');self.assertEqual((r['caller_cases'],r['caller_runs'],r['original_caller_words'],r['fitted_original_literal_access_cut_pairs']),(80,240,17,202));self.assertEqual(len(r['effective_dead_path_controls']),2);self.receipt('inventory-v26')
    def test_06_original_script_wrappers_and_scalar_smoother(self):
        r=self.receipt('connected-v16');self.assertEqual((r['cases'],r['runs'],r['standalone_wrapper_cases']),(1440,2880,36));self.assertEqual(r['provider_executed_words'],{'0x1509be40':92,'0x1509bfb0':92,'0x150495b0':52})
    def test_07_native_cross_TU_and_effective_source_controls(self):
        r=self.receipt('native-v17');self.assertEqual((r['vectors'],r['total_positive_calls'],len(r['effective_source_controls'])),(515,4635,10));self.assertEqual(set(r['profiles']),{'O0','O2-LTO','O3-LTO'})
    def test_08_complete_linked_image(self):context.verify_image()
if __name__=='__main__':unittest.main()
