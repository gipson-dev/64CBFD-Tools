"""Fresh direct C, object, guest, native, caller, fault and relocation checks."""
import unittest
from tools.experiments import game_position_effect_provider_151bf0c8_match as source
from tools.tests import game_position_effect_provider_151bf0c8_programs as programs
from tools.tests import game_position_effect_provider_151bf0c8_execution as execution
from tools.tests import game_position_effect_provider_151bf0c8_native as native
from tools.tests import game_position_effect_provider_151bf0c8_callers as callers
from tools.tests import game_position_effect_provider_151bf0c8_faults as faults
from tools.tests import game_position_effect_provider_151bf0c8_rebases as rebases
class PositionEffectProviderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_direct_retail_words_and_bindings(self):programs.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_and_effective_controls(self):native.main()
    def test_changed_full_caller_and_connected_new_leaf(self):callers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
