"""Rebuild and check the randomized point emitter and both callers."""
import json
import unittest
from tools.experiments import game_point_effect_emitter_15150f90_match as c


class PointEffectEmitterTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (155, 0))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_14_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (200, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 14))

    def test_guest_callers(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['executions'], r['caller_cases']), (786, 84))
        self.assertEqual((r['visited'], r['actual_RNG_cases']), (155, 112))

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v33')['cut_executions'], 762)

    def test_zero_divisors_and_prefixes(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['software_breaks'], r['bounded_negative_count_prefixes']), (8, 2))

    def test_native(self):
        r = self.receipt('native-v35')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (189, 18))
        self.assertEqual((r['actual_C_callers'], r['caller_vectors']), (2, 21))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
