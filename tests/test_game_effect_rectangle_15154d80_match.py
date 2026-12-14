"""Rebuild and check the effect rectangle renderer through the two mode-one registrations."""
import json
import unittest
from tools.experiments import game_effect_rectangle_15154d80_match as c


class EffectRectangleTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (451, 0))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_10_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (240, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 10))
        self.assertEqual(p['split_pairs_rejected'], 14)
        self.assertEqual(p['wrong_pairs_rejected'], 7)

    def test_guest_callers(self):
        r = self.receipt('guest-v34')
        self.assertEqual((r['executions'], r['caller_cases']), (1830, 305))
        self.assertEqual(r['registry_columns'], [87, 93])
        self.assertTrue(r['real_visibility_helpers'])
        self.assertEqual(r['outcomes'], dict(draw=1638, view=48, mode=48, active=48, time=48))

    def test_guest_faults(self):
        r = self.receipt('guest-v34')
        self.assertEqual(r['cut_executions'], 831)
        self.assertEqual(len(r['mutations']), 15)

    def test_texture_dimension_conversion(self):
        r = self.receipt('guest-v34')
        # Both dimensions are unsigned halfwords. Neither sign correction is reachable.
        self.assertEqual(r['visited'], 443)
        self.assertEqual(r['miss'], [215, 216, 217, 218, 226, 227, 228, 229])

    def test_native(self):
        r = self.receipt('native-v37')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (915, 36))
        self.assertEqual((r['actual_C_callers'], r['registered_guest_vectors']), (0, 305))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
