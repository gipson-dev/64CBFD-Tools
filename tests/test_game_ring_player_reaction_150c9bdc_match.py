"""A qualified ring callback with original handler, owner pool and exact image."""
import unittest
from tools.experiments import game_ring_player_reaction_150c9bdc_match as context
class RingPlayerReactionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_original_interfaces_and_full_parent_ABI(self):
        from tools.tests import game_ring_player_reaction_150c9bdc_match_interfaces as packet
        from tools.tests import game_ring_player_reaction_150c9bdc_match_abi as test
        packet.main();test.main()
    def test_02_guest_and_original_event_handler(self):
        from tools.tests import game_ring_player_reaction_150c9bdc_match_guest as test
        test.main()
    def test_03_original_callback_and_effective_controls(self):
        from tools.tests import game_ring_player_reaction_150c9bdc_match_caller as test
        test.main()
    def test_04_native32_actual_provider_and_controls(self):
        from tools.tests import game_ring_player_reaction_150c9bdc_match_native as test
        test.main()
    def test_05_padders_guards_rebases_and_faults(self):
        from tools.tests import game_ring_player_reaction_150c9bdc_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_ring_player_reaction_150c9bdc_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
