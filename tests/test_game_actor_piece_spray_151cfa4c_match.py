"""Rebuild and check the actor pieces and spray and both original caller windows."""
import json
import unittest
from tools.experiments import game_actor_piece_spray_151cfa4c_match as c


class ActorPieceSprayTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (256, 138))
        self.assertEqual(r['stale_controls'], 138)

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_16_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (584, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 40))
        self.assertEqual(p['private_spill_words'], 0)
        self.assertEqual(p['data_addresses'], 12)

    def test_guest_caller(self):
        r = self.receipt('guest-v15')
        self.assertEqual((r['executions'], r['caller_window_profiles']), (336, 48))
        self.assertEqual(len(r['mutations']), 20)

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v15')['interrupted_prefix_runs'], 1701)

    def test_spray_descriptor(self):
        self.assertTrue(self.receipt('guest-v15')['spray_canaries_checked'])
        self.assertEqual(self.receipt('native-v16')['initialized_spray_bytes'], 128)

    def test_native(self):
        r = self.receipt('native-v16')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (162, 36))
        self.assertTrue(r['strict_aliasing'] and r['UBSan_trap'] and r['SDK32'])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
