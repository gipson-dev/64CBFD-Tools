"""Record HUD source, ABI, native modes, caller, faults and relocations."""
import unittest
from tools.experiments import game_record_hud_151ec3e8_match as source
from tools.tests import game_record_hud_151ec3e8_models as models
from tools.tests import game_record_hud_151ec3e8_native as native
from tools.tests import game_record_hud_151ec3e8_caller as caller
from tools.tests import game_record_hud_151ec3e8_faults as faults
from tools.tests import game_record_hud_151ec3e8_rebases as rebases
from tools.tests import game_record_hud_151ec3e8_stubs as stubs
class RecordHudTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_finite_guest(self):models.main()
    def test_02_native_SDK32_and_rounding_modes(self):native.main()
    def test_03_complete_original_dispatcher(self):caller.main()
    def test_04_literal_fault_and_exceptional_prefixes(self):faults.main()
    def test_05_actual_GNU_carry_seams(self):rebases.main()
    def test_06_typed_placeholder_home_guards(self):stubs.main()
if __name__=='__main__':unittest.main()
