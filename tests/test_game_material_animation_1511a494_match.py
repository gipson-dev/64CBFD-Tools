"""Material animation owner, address order, ABI, runtime effects and full image."""
import json
import unittest
from tools.experiments import game_material_animation_1511a494_match as c


class MaterialAnimationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def receipt(self, name):
        result = json.loads((c.O / (name + '.json')).read_bytes())
        self.assertTrue(result['passed'])
        return result

    def test_owner_and_padding(self):
        r = self.receipt('qualification-v40')
        self.assertEqual((r['raw_words'], r['direct_words'], r['frame']), (154, 152, 104))
        self.assertEqual((r['new_guards'], r['unchanged_neighbors']), (2, 83))
        self.assertTrue(r['whole_generated_owner_equals_independent_original_substitution'])

    def test_rebased_address_order(self):
        r = self.receipt('proof-v45')
        self.assertEqual((r['independent_GNU_links'], r['effective_relocation_controls']), (15, 6))

    def test_guest_and_faults(self):
        r = self.receipt('guest-v42')
        self.assertEqual((r['cases'], r['access_cuts'], r['first_spill_fault_pairs']), (1258, 326, 2))
        self.assertTrue(r['all_register_memory_trace_and_fault_states_equal'])

    def test_callers(self):
        r = self.receipt('caller-v43')
        self.assertEqual((r['original_windows'], r['runs']), (4, 432))

    def test_interfaces(self):
        r = self.receipt('interfaces-v47')
        self.assertEqual((r['typed_C_callers'], r['effective_abi_controls']), (3, 15))

    def test_loader_failure_and_queue(self):
        r = self.receipt('witness-v46')
        self.assertEqual((r['runs'], r['untouched_and_read'], r['untouched_read_and_queued']), (648, 72, 48))

    def test_defined_native_inputs(self):
        r = self.receipt('native-v44')
        self.assertEqual((r['vectors'], r['positive_entries'], r['effective_C_controls']), (570, 1710, 18))

    def test_current_complete_image(self):
        self.assertTrue(c.verify_image()['passed'])

    def test_fingerprints(self):
        self.assertTrue(c.fingerprints()['passed'])


if __name__ == '__main__':
    unittest.main()
