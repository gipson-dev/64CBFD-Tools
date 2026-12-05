"""Menu initializer behavior, SDK32, original gate, faults and actual relocations."""
import unittest
from tools.experiments import game_menu_resource_init_151edf4c_match as source
from tools.tests import game_menu_resource_init_151edf4c_models as models
from tools.tests import game_menu_resource_init_151edf4c_native as native
from tools.tests import game_menu_resource_init_151edf4c_caller as caller
from tools.tests import game_menu_resource_init_151edf4c_faults as faults
from tools.tests import game_menu_resource_init_151edf4c_rebases as rebases
class MenuResourceInitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_finite_guest(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_selector_gate(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
