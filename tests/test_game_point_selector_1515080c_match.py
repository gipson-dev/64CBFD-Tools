"""Rebuild and check the point selector and four caller setup blocks."""
import json
import unittest
from tools.experiments import game_point_selector_1515080c_match as c


class PointSelectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def receipt(self, name):
        result = json.loads((c.O / (name + '.json')).read_bytes())
        self.assertTrue(result['passed'])
        return result

    def test_owner_and_padding(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['original_substitution_whole_object_equal'])
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (41, 40))
        self.assertEqual((r['direct'], r['new_guards']), (324, 0))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_19_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (288, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 19))
        self.assertEqual(p['split_pairs_rejected'], 2)
        self.assertTrue(p['wrong_pair_rejected'])

    def test_guest_callers(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['executions'], r['caller_cases']), (714, 64))
        self.assertEqual((r['visited'], r['actual_RNG_cases']), (320, 112))
        self.assertEqual(r['miss'], ['0x15150bcc', '0x15150bd0', '0x15150bd4', '0x15150bd8'])
        self.assertEqual((r['bounded_factory_success'], r['bounded_factory_failure']), (684, 334))
        self.assertTrue(r['real_heading'] and r['real_copy'] and r['real_trig'])
        self.assertEqual((r['inconsistent_occupancy_wrap_executions'], r['visited_including_wrap']), (3, 323))

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v33')['cut_executions'], 2478)

    def test_zero_divisors_and_allocation_failures(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['software_breaks'], r['allocation_failures']), (10, 10))

    def test_native(self):
        r = self.receipt('native-v36')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (342, 30))
        self.assertEqual((r['actual_C_callers'], r['caller_descriptor_vectors']), (0, 32))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
