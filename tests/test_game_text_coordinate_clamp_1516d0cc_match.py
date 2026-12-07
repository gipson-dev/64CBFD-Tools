"""Text coordinate clamp, real cosine, owner guards and exact linked image."""
import unittest
from tools.experiments import game_text_coordinate_clamp_1516d0cc_match as context
class TextCoordinateClampTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_original_interfaces_and_full_parent_ABI(self):
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_interfaces as interfaces
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_abi as abi
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_arguments as arguments
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_cosine as cosine
        interfaces.main();abi.main();arguments.main();cosine.main()
        assert 'extern s32 D_800BE628;'in(context.O/'selected-source-v32.c').read_text()
        assert 'extern s32  D_800BE628;'in(context.B/'conker/include/variables.h').read_text()
    def test_02_guest_and_actual_cosine(self):
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_guest as test
        test.main()
    def test_03_original_callback_and_effective_controls(self):
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_caller as test
        test.main()
    def test_04_native32_actual_provider_and_controls(self):
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_text_coordinate_clamp_1516d0cc_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
