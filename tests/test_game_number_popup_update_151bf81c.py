"""Fresh direct C, object, guest, native, caller, fault and relocation checks."""
import unittest
from tools.experiments import game_number_popup_update_151bf81c_match as source
from tools.tests import game_number_popup_update_151bf81c_programs as programs
from tools.tests import game_number_popup_update_151bf81c_execution as execution
from tools.tests import game_number_popup_update_151bf81c_native as native
from tools.tests import game_number_popup_update_151bf81c_callers as callers
from tools.tests import game_number_popup_update_151bf81c_faults as faults
from tools.tests import game_number_popup_update_151bf81c_rebases as rebases
class NumberPopupUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_direct_retail_words_and_bindings(self):programs.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_and_effective_controls(self):native.main()
    def test_full_original_resource_dispatcher(self):callers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
