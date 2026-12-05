"""Timed HUD whole source, ABI, guest, native and normalized fault checks."""
import unittest
from tools.experiments import game_timed_hud_151ec1f0_match as source
from tools.tests import game_timed_hud_151ec1f0_models as models
from tools.tests import game_timed_hud_151ec1f0_native as native
from tools.tests import game_timed_hud_151ec1f0_caller as caller
from tools.tests import game_timed_hud_151ec1f0_faults as faults
from tools.tests import game_timed_hud_151ec1f0_rebases as rebases
class TimedHudTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_finite_guest(self):models.main()
    def test_02_native_SDK32_profiles_and_controls(self):native.main()
    def test_03_original_caller_and_finalizer(self):caller.main()
    def test_04_literal_fault_alias_prefixes(self):faults.main()
    def test_05_actual_GNU_relocation_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
