"""Rebuild and check the surface emitter and both caller setup blocks."""
import json
import unittest
from tools.experiments import game_surface_effect_emitter_15150d1c_match as c


class SurfaceEffectEmitterTests(unittest.TestCase):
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
        self.assertEqual((r['direct'], r['new_guards']), (157, 0))

    def test_call_bindings(self):
        r = self.receipt('qualification-v31')
        self.assertTrue(r['both_padders_checked'] and r['all_10_JALs_verified'])
        self.assertEqual((r['frame'], r['alignment_words']), (208, 0))
        p = self.receipt('proof-v8')
        self.assertEqual((p['independent_GNU_links'], p['distinct_binding_mutations']), (15, 10))

    def test_guest_callers(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['executions'], r['caller_cases']), (702, 32))
        self.assertEqual((r['visited'], r['actual_RNG_cases']), (157, 112))
        self.assertTrue(r["real_zone_code"] and r["caller_setup_blocks_only"])

    def test_guest_faults(self):
        self.assertEqual(self.receipt('guest-v33')['cut_executions'], 684)

    def test_zero_divisors_and_prefixes(self):
        r = self.receipt('guest-v33')
        self.assertEqual((r['software_breaks'], r['bounded_negative_count_prefixes']), (8, 2))

    def test_native(self):
        r = self.receipt('native-v35')
        self.assertEqual((r['positive_entries'], r['effective_C_controls']), (336, 24))
        self.assertEqual((r['actual_C_callers'], r['caller_descriptor_vectors']), (0, 16))

    def test_linked_image(self):
        self.assertTrue(c.verify_image()['current_complete_image_fresh'])
