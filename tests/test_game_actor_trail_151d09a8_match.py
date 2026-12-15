"""Rebuild and check the actor trail and its original caller."""
import json
import unittest
from tools.experiments import game_actor_trail_151d09a8_match as c


class ActorTrailTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (287, 67))
        self.assertEqual(r['stale_controls'], 67)

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_12_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (488, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 48))
        self.assertEqual(p['private_spill_words'], 0)
        self.assertEqual(p['data_addresses'], 18)

    def test_guest_caller(self):
        r = self.receipt('guest-v15')
        self.assertEqual((r['executions'], r['caller_window_profiles']), (228, 26))
        self.assertEqual(len(r['mutations']), 22)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v15')['interrupted_prefix_runs'], 1785)

    def test_particle_descriptor(self):
        self.assertTrue(self.receipt('guest-v15')['particle_canaries_checked'])
        self.assertEqual(self.receipt('native-v16')['initialized_particle_bytes'], 109)

    def test_native(self):
        r = self.receipt('native-v16')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (114, 36))
        self.assertEqual((r['actual_C_callers'], r['through_caller']), (1, 39))
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
