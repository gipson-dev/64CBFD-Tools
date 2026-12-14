"""Rebuild and check the actor effect bursts and the original caller window."""
import json
import unittest
from tools.experiments import game_actor_effect_bursts_150be494_match as c


class ActorEffectBurstTests(unittest.TestCase):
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
        self.assertEqual((r['owner_functions'], r['unchanged_neighbors']), (8, 7))
        self.assertEqual((r['direct'], r['new_guards']), (207, 31))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_7_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (352, 1))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 43))
        self.assertEqual(p['independent_scheduling_words'], 31)
        self.assertEqual(p['data_addresses'], 18)

    def test_guest_caller(self):
        r = self.receipt('guest-v25')
        self.assertEqual((r['executions'], r['caller_window_profiles']), (240, 16))
        self.assertEqual(len(r['mutations']), 14)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v25')['interrupted_prefix_runs'], 747)

    def test_schedule_and_stale_guards(self):
        r = self.receipt('guard-controls-v24')
        self.assertEqual(len(r['rejections']), 62)
        self.assertEqual(len(r['omitting_guards_only_changed_offsets']), 31)
        self.assertEqual(self.receipt('permutation')['dependency_independent_crossings'], 26)

    def test_native(self):
        r = self.receipt('native-v25')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (120, 30))
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
