"""Direct distance-trigger C, SDK32, whole-owner and strict-image qualification."""
import unittest
from tools.experiments import game_actor_distance_trigger_1515fc60_match as context
from tools.tests import game_actor_distance_trigger_1515fc60_match_abi as abi,game_actor_distance_trigger_1515fc60_match_guest as guest,game_actor_distance_trigger_1515fc60_match_native as native,game_actor_distance_trigger_1515fc60_match_connected as connected,game_actor_distance_trigger_1515fc60_match_objects as objects,game_actor_distance_trigger_1515fc60_match_rebases as rebases,game_actor_distance_trigger_1515fc60_match_images as images
class ActorDistanceTriggerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_void_callback_ABI_and_field_views(self):abi.main()
    def test_02_guest_boundaries_and_mutations(self):guest.main()
    def test_03_SDK32_rounding_and_effective_controls(self):native.main()
    def test_04_original_dispatcher_and_distance_helper(self):connected.main()
    def test_05_both_whole_owner_padders(self):objects.main()
    def test_06_relocations_and_dispatched_access_cuts(self):rebases.main()
    def test_07_actual_Make_and_whole_image(self):images.main()
if __name__=='__main__':unittest.main()
