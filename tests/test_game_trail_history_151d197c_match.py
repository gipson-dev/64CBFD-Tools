"""Rebuild and check the trail history and its original caller."""
import json
import unittest
from tools.experiments import game_trail_history_151d197c_match as c


class TrailHistoryTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (199, 0))
        self.assertEqual(r['prior_owner_guards'], 510)

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['raw_and_padded_equal'])
        self.assertEqual((r['frame'], r['alignment_words']), (72, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['word_mutations']), (5, 199))
        self.assertEqual(p['target_relocations'], 0)
        self.assertEqual((p['dispatch_mutations'], p['complete_caller_words']), (3, 100))

    def test_guest_caller(self):
        r = self.receipt('guest-v17')
        self.assertEqual((r['executions'], r['dispatcher_profiles']), (1506, 278))
        self.assertEqual(len(r['mutations']), 9)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v17')['interrupted_prefix_runs'], 1083)

    def test_trail_paths(self):
        r = self.receipt('guest-v17')
        self.assertTrue(r['independent_visible_oracle'] and r['FCSR_unsigned_conversion_paths'])
        self.assertEqual((r['instruction_count_visited'], r['unreachable_copies']), (197, [107, 168]))

    def test_native(self):
        r = self.receipt('native-v16')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (1344, 27))
        self.assertEqual((r['actual_C_callers'], r['through_caller']), (1, 672))
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
