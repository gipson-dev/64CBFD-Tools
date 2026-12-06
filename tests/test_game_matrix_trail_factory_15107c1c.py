"""Matrix-linked trail: direct bytes, SDK32, one caller, faults and JAL rebases."""
import unittest
from tools.experiments import game_matrix_trail_factory_15107c1c_match as source
from tools.tests import game_matrix_trail_factory_15107c1c_models as models
from tools.tests import game_matrix_trail_factory_15107c1c_native as native
from tools.tests import game_matrix_trail_factory_15107c1c_caller as caller
from tools.tests import game_matrix_trail_factory_15107c1c_faults as faults
from tools.tests import game_matrix_trail_factory_15107c1c_rebases as rebases
class MatrixTrailFactoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_three_original_call_windows(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
