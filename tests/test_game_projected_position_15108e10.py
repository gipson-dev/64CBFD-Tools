"""Projected position: symbolic transport, SDK32, full dispatcher, literal prefixes and relocations."""
import unittest
from tools.experiments import game_projected_position_15108e10_match as source
from tools.tests import game_projected_position_15108e10_models as models
from tools.tests import game_projected_position_15108e10_native as native
from tools.tests import game_projected_position_15108e10_caller as caller
from tools.tests import game_projected_position_15108e10_faults as faults
from tools.tests import game_projected_position_15108e10_rebases as rebases
class ProjectedPositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_registered_dispatcher_and_cleanup(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
