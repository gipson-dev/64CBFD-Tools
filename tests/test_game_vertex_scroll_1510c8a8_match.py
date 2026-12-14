"""Rebuild and check the vertex scroll, constructor and frame caller."""
import json
import unittest
from tools.experiments import game_vertex_scroll_1510c8a8_match as c


class VertexScrollTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def receipt(self, name):
        result = json.loads((c.O / (name + '.json')).read_bytes())
        self.assertTrue(result['passed'])
        return result

    def test_owner_and_padding(self):
        r = self.receipt('qualification-v12')
        self.assertTrue(r['original_substitution_whole_object_equal'])
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (14, 13))
        self.assertEqual((r['direct'], r['new_guards']), (151, 0))

    def test_literal_and_carries(self):
        r = self.receipt('qualification-v12')
        self.assertTrue(r['both_padders_checked'] and r['float_at_original_address'])
        self.assertFalse(r['duplicated_float'])
        self.assertEqual((r['frame'], r['alignment_words']), (104, 3))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 12))

    def test_guest_caller(self):
        r = self.receipt('guest-v17')
        self.assertEqual((r['executions'], r['caller_cases']), (1980, 330))
        self.assertEqual((r['visited'], len(r['unreachable_u16_sign_fixups'])), (145, 6))

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v17')['cut_executions'], 1932)

    def test_constructed_runs(self):
        r = self.receipt('setup-v18')
        self.assertEqual((r['cases'], r['secondary_only']), (64, 16))
        self.assertEqual(len(r['distinct_guest_offset_pairs']), 4)

    def test_native(self):
        r = self.receipt('native-v19')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (1662, 18))
        self.assertEqual(r['caller_vectors'], 277)

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
