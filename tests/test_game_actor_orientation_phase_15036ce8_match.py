"""Complete orientation-phase C, bounded services and strict image qualification."""
import json
import subprocess
import sys
import unittest
from tools.experiments import game_actor_orientation_phase_15036ce8_match as context


class ActorOrientationPhaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        context.prepare_run()

    def role(self, name):
        result = subprocess.run([sys.executable, '-B', '-m', 'tools.tests.game_actor_orientation_phase_15036ce8_match_' + name],
                                cwd=context.TOOLROOT.parent, capture_output=True, text=True)
        (context.O / ('role-' + name + '.log')).write_text(result.stdout + result.stderr)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:] + result.stderr[-4000:])

    def test_01_fresh_complete_owner_raw_sections_and_owned_switch(self):
        for name in ('selection-v8', 'sections-v14', 'neighbor-screen-v7'):
            self.assertTrue(json.loads((context.O / (name + '.json')).read_bytes())['passed'])

    def test_02_guest_complete_streams_live_arguments_and_private_homes(self):
        self.role('guest')

    def test_03_SDK32_typed_objects_and_services_O0_O2_O3(self):
        self.role('native')

    def test_04_eighteen_effective_C_semantic_negatives(self):
        self.role('controls')

    def test_05_minimum_ABI_argument_flow_and_table_snapshots(self):
        receipt = json.loads((context.O / 'interfaces-v13.json').read_bytes())
        self.assertTrue(receipt['passed'])
        self.assertEqual(receipt['SDK_layout_pins'], 13)
        self.assertEqual(receipt['effective_type_layout_arity_rejects'], 10)

    def test_06_all_guard_failures_actual_table_rebases_and_access_cuts(self):
        self.role('objects')

    def test_07_both_providers_unmatched_and_caller_boundary_explicit(self):
        inventory = json.loads((context.O / 'inventory-v4.json').read_bytes())
        self.assertFalse(inventory['actual_direct_callers'])
        self.assertEqual(inventory['exact_word_pointer_literals'], ['0x22d044'])
        providers = inventory['original_providers']
        self.assertEqual({name:row['words'] for name,row in providers.items()},
                         {'func_150379DC':441, 'func_15038620':1293})
        self.assertTrue(all(not row['current_complete_ELF_slot_equals_original'] for row in providers.values()))
        receipt = json.loads((context.O / 'interfaces-v13.json').read_bytes())
        self.assertTrue(receipt['literal_region_purpose_and_actual_indirect_caller_unestablished'])
        self.assertTrue(receipt['no_original_caller_execution_claim'])

    def test_08_independent_complete_image_prediction(self):
        context.verify_image()


if __name__ == '__main__':
    unittest.main()
