"""Complete actor trail updater: bytes, SDK32, original parent/factory, faults and relocations."""
import unittest
from tools.experiments import game_actor_trail_update_151b65d4_match as source
from tools.tests import game_actor_trail_update_151b65d4_models as models
from tools.tests import game_actor_trail_update_151b65d4_native as native
from tools.tests import game_actor_trail_update_151b65d4_caller as caller
from tools.tests import game_actor_trail_update_151b65d4_helpers as helpers
from tools.tests import game_actor_trail_update_151b65d4_faults as faults
from tools.tests import game_actor_trail_update_151b65d4_rebases as rebases
class TrailUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_packet(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_complete_parent(self):caller.main()
    def test_04_original_factory_copy(self):helpers.main()
    def test_05_literal_fault_prefixes(self):faults.main()
    def test_06_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
