"""Rebuild the animation command dispatcher and check both handlers and data."""
import json
import unittest
from tools.experiments import game_animation_effect_dispatch_1506de84_match as c


class AnimationEffectDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def receipt(self, name):
        result = json.loads((c.O / (name + '.json')).read_bytes())
        self.assertTrue(result['passed'])
        return result

    def test_owner_and_padding(self):
        r = self.receipt('qualification-v6')
        self.assertTrue(r['original_substitution_whole_object_equal'])
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (328, 327))
        self.assertEqual((r['direct'], r['new_guards']), (154, 0))

    def test_switch(self):
        r = self.receipt('direct-qualification-v5')
        self.assertEqual((r['table_entries'], r['table_relocations']), (14, [28, 36]))
        self.assertTrue(r['table_exact'])
        self.assertFalse(self.receipt('qualification-v6')['duplicated_table'])

    def test_symbol_carries(self):
        r = self.receipt('proof-v8')
        self.assertEqual(r['independent_GNU_links'], 15)
        self.assertEqual(r['checked_jump_table_entries'], 70)

    def test_guest_caller(self):
        r = self.receipt('guest-v7')
        self.assertTrue(r['all_154_words_visited'])
        self.assertEqual((r['executions'], r['caller_cases']), (2190, 365))

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v7')['cut_executions'], 708)

    def test_native(self):
        r = self.receipt('native-v10')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (2160, 18))
        self.assertEqual(r['caller_vectors'], 355)

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
