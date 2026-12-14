"""Rebuild and check the spray emitter and its neighbor with two original callers."""
import json
import unittest
from tools.experiments import game_spray_emitter_15151a38_match as c


class SprayEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def receipt(self, name):
        result = json.loads((c.O / (name + '.json')).read_bytes())
        self.assertTrue(result['passed'])
        return result

    def test_owner_and_padding(self):
        r = self.receipt('qualification-v41')
        self.assertTrue(r['original_substitution_whole_object_equal'])
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (41, 40))
        self.assertEqual((r['direct'], r['new_guards']), (205, 0))
        self.assertEqual((r['direct_neighbor_words'], r['removed_neighbor_guards']), (202, 37))

    def test_call_bindings(self):
        r = self.receipt('qualification-v41')
        self.assertTrue(r['both_padders_checked'] and r['all_14_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (248, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 14))

    def test_guest_callers(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['executions'], r['caller_cases']), (564, 16))
        self.assertEqual((r['visited'], r['actual_RNG_cases']), (406, 72))
        self.assertEqual(r['miss'], ['0x15151c00'])
        self.assertEqual((r['real_factory_success'], r['real_factory_failure']), (184, 90))

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v33')['cut_executions'], 2634)

    def test_zero_divisors_and_prefixes(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['software_breaks'], r['bounded_prefixes']), (20, 8))

    def test_native(self):
        r = self.receipt('native-v35')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (228, 24))
        self.assertEqual((r['actual_C_callers'], r['caller_descriptor_vectors']), (0, 12))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
