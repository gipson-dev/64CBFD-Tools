"""Typed dynamics constructor: all-path bytes, original providers and strict image."""
import json,unittest
from tools.experiments import game_tagged_dynamics_constructor_1518a3c0_match as context
class TaggedDynamicsConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_interfaces_and_all_path_symbolic_bytes(self):
        for n in('inventory-v6','interfaces-v8','static-v22','selection-v23'):self.assertTrue(json.loads((context.O/(n+'.json')).read_bytes())['passed'])
    def test_02_guest_original_RNG_factory_and_three_copies(self):
        from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_guest as test
        test.main()
    def test_03_three_complete_parent_streams(self):
        from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_caller as test
        test.main()
    def test_04_native32_SDK_promotions_and_controls(self):
        from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
