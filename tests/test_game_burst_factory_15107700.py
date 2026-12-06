"""Actor-linked trail: bytes, packets, SDK32, three callers, faults and JAL rebases."""
import unittest
from tools.experiments import game_burst_factory_15107700_match as source
from tools.tests import game_burst_factory_15107700_models as models
from tools.tests import game_burst_factory_15107700_native as native
from tools.tests import game_burst_factory_15107700_caller as caller
from tools.tests import game_burst_factory_15107700_faults as faults
from tools.tests import game_burst_factory_15107700_rebases as rebases
class BurstFactoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_three_original_call_windows(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
