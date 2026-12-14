"""Rebuild and check the preset emitter and both caller setup blocks."""
import json
import unittest
from tools.experiments import game_preset_emitter_15150400_match as c


class PresetEmitterTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (258, 1))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_19_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (240, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 19))
        self.assertEqual(p['controlled_raw_mask_differences'], 1)
        self.assertEqual(r['flag_values_verified'], 256)

    def test_guest_callers(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['executions'], r['caller_cases']), (1164, 24))
        self.assertEqual((r['visited'], r['actual_RNG_cases']), (258, 60))
        self.assertEqual(r['miss'], ['0x151505b4'])
        self.assertEqual((r['bounded_factory_success'], r['bounded_factory_failure']), (404, 196))
        self.assertTrue(r['real_heading'] and r['real_copy'])

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v33')['cut_executions'], 1434)

    def test_zero_divisors_and_prefixes(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['software_breaks'], r['bounded_prefixes']), (10, 2))

    def test_native(self):
        r = self.receipt('native-v35')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (564, 24))
        self.assertEqual((r['actual_C_callers'], r['caller_descriptor_vectors']), (0, 12))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
