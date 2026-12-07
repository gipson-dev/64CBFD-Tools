"""Line dispatcher: loop induction, escaped caller vectors and exact full image."""
import unittest
from tools.experiments import game_line_dispatch_1514c470_match as context
class LineDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_original_interfaces_ABI_and_loop_induction(self):
        from tools.tests import game_line_dispatch_1514c470_match_interfaces as interfaces
        from tools.tests import game_line_dispatch_1514c470_match_abi as abi
        from tools.tests import game_line_dispatch_1514c470_match_structural as structural
        from tools.tests import game_line_dispatch_1514c470_match_induction as induction
        interfaces.main();abi.main();structural.main();induction.main()
    def test_02_guest_and_escaped_contexts(self):
        from tools.tests import game_line_dispatch_1514c470_match_guest as test
        test.main()
    def test_03_original_parents_and_return_controls(self):
        from tools.tests import game_line_dispatch_1514c470_match_caller as test
        test.main()
    def test_04_native32_typed_callback_and_controls(self):
        from tools.tests import game_line_dispatch_1514c470_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_line_dispatch_1514c470_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_line_dispatch_1514c470_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
