"""Constructor semantics, SDK32 ABI, incoming window, literal faults and rebases."""
import unittest
from tools.experiments import game_display_list_resource_151ed90c_match as source
from tools.tests import game_display_list_resource_151ed90c_models as models
from tools.tests import game_display_list_resource_151ed90c_native as native
from tools.tests import game_display_list_resource_151ed90c_caller as caller
from tools.tests import game_display_list_resource_151ed90c_faults as faults
from tools.tests import game_display_list_resource_151ed90c_rebases as rebases
class DisplayListResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_finite_guest(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_incoming_window(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
