"""Rebuild and check the ribbon update and its original caller."""
import json
import unittest
from tools.experiments import game_ribbon_update_151cec54_match as c


class RibbonUpdateTests(unittest.TestCase):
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
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (52, 51))
        self.assertEqual((r['direct'], r['new_guards']), (247, 64))
        self.assertEqual((r['prior_owner_guards'], r['stale_controls']), (567, 64))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and not r['raw_and_padded_equal'])
        self.assertEqual((r['frame'], r['alignment_words']), (176, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['word_mutations']), (15, 307))
        self.assertEqual((p['target_relocations'], p['distinct_binding_mutations']), (8, 32))
        self.assertEqual((p['dispatch_mutations'], p['complete_caller_words']), (5, 100))

    def test_guest_caller(self):
        r = self.receipt('guest-v17')
        self.assertEqual((r['executions'], r['dispatcher_profiles']), (2622, 454))
        self.assertEqual(len(r['mutations']), 38)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v17')['interrupted_prefix_runs'], 1896)

    def test_ribbon_paths(self):
        r = self.receipt('guest-v17')
        self.assertTrue(r['independent_visible_oracle'] and r['helper_words'] == 29)
        self.assertEqual((r['instruction_count_visited'], r['unvisited_words']), (305, [53, 153]))

    def test_native(self):
        r = self.receipt('native-v16')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (2400, 27))
        self.assertEqual((r['actual_C_callers'], r['through_caller']), (1, 1200))
        self.assertEqual(r['actual_C_helpers'], 2)
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
