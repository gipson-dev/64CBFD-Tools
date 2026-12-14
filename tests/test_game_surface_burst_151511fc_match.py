"""Rebuild and check the surface burst emitter and the caller setup block."""
import json
import unittest
from tools.experiments import game_surface_burst_151511fc_match as c


class SurfaceBurstTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (285, 0))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_23_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (328, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 23))
        self.assertEqual(p['split_pairs_rejected'], 2)
        self.assertTrue(p['wrong_pair_rejected'])

    def test_guest_callers(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['executions'], r['caller_cases']), (384, 24))
        self.assertEqual((r['visited'], r['actual_RNG_cases']), (284, 60))
        self.assertEqual(r['miss'], ['0x15151508'])
        self.assertEqual((r['real_factory_success'], r['real_factory_failure']), (308, 152))
        self.assertTrue(r['real_normalization_dot_and_projection'])

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v33')['cut_executions'], 2454)

    def test_zero_divisors_and_prefixes(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['software_breaks'], r['bounded_prefixes']), (2, 4))

    def test_native(self):
        r = self.receipt('native-v35')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (183, 24))
        self.assertEqual((r['actual_C_callers'], r['caller_descriptor_vectors']), (0, 12))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
