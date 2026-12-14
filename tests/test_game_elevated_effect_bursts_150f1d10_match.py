"""Rebuild and check the elevated effect bursts and the original caller window."""
import json
import unittest
from tools.experiments import game_elevated_effect_bursts_150f1d10_match as c


class ElevatedEffectBurstTests(unittest.TestCase):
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
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (44, 43))
        self.assertEqual((r['direct'], r['new_guards']), (246, 2))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_11_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (240, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 35))
        self.assertEqual(p['private_spill_words'], 2)
        self.assertEqual(p['data_addresses'], 12)

    def test_guest_caller(self):
        r = self.receipt('guest-v15')
        self.assertEqual((r['executions'], r['caller_window_profiles']), (240, 16))
        self.assertEqual(len(r['mutations']), 13)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v15')['interrupted_prefix_runs'], 687)

    def test_private_spill_and_stale_guards(self):
        r = self.receipt('qualification-v31')
        self.assertEqual(len(r['stale_controls']), 2)
        self.assertTrue(self.receipt('guest-v15')['raw_private_spill_address_normalization_only'])

    def test_native(self):
        r = self.receipt('native-v16')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (120, 30))
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
