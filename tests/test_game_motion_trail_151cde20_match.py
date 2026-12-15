"""Rebuild and check the motion trail and its original caller."""
import json
import unittest
from tools.experiments import game_motion_trail_151cde20_match as c


class MotionTrailTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (147, 257))
        self.assertEqual((r['insertions'], r['word_replacements']), (3, 257))
        self.assertEqual((r['prior_owner_guards'], r['stale_controls']), (980, 257))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and not r['raw_and_padded_equal'])
        self.assertEqual((r['frame'], r['alignment_words']), (192, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['word_mutations']), (15, 407))
        self.assertEqual((p['target_relocations'], p['distinct_binding_mutations']), (18, 198))
        self.assertEqual((p['dispatch_mutations'], p['complete_caller_words']), (9, 52))

    def test_guest_caller(self):
        r = self.receipt('guest-v17')
        self.assertEqual((r['executions'], r['dispatcher_profiles']), (1872, 336))
        self.assertEqual(len(r['mutations']), 54)
        self.assertEqual(r['modeled_helpers'], 5)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v17')['interrupted_prefix_runs'], 3970)

    def test_trail_paths(self):
        r = self.receipt('guest-v17')
        self.assertTrue(r['independent_visible_oracle'] and r['helper_words_checked'] == 339)
        self.assertEqual((r['instruction_count_visited'], r['unvisited_words']), (406, [107]))

        self.assertEqual((r['controlled_failure_profiles'], r['real_memcpy_calls_per_stream']), (144, 392))

    def test_native(self):
        r = self.receipt('native-v16')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (1728, 30))
        self.assertEqual((r['actual_C_callers'], r['through_caller']), (1, 864))
        self.assertEqual(r['modeled_helpers'], 6)
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
