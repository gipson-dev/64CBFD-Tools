"""Complete actor trail updater: bytes, SDK32, original parent/factory, faults and relocations."""
import unittest
from tools.experiments import game_trail_history_update_151b7998_match as source
from tools.tests import game_trail_history_update_151b7998_models as models
from tools.tests import game_trail_history_update_151b7998_native as native
from tools.tests import game_trail_history_update_151b7998_caller as caller
from tools.tests import game_trail_history_update_151b7998_faults as faults
from tools.tests import game_trail_history_update_151b7998_rebases as rebases
class TrailUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_packet(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_complete_parent(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
