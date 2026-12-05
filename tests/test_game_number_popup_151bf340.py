"""Fresh C, object, symbolic, guest, native, caller, fault and relocation checks."""
import unittest
from tools.experiments import game_number_popup_151bf340_match as source
from tools.tests import game_number_popup_151bf340_programs as programs
from tools.tests import game_number_popup_151bf340_proof as proof
from tools.tests import game_number_popup_151bf340_execution as execution
from tools.tests import game_number_popup_151bf340_native as native
from tools.tests import game_number_popup_151bf340_callers as callers
from tools.tests import game_number_popup_151bf340_faults as faults
from tools.tests import game_number_popup_151bf340_rebases as rebases
class NumberPopupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_symbolic_projection_and_effective_controls(self):programs.main();proof.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_and_effective_controls(self):native.main()
    def test_full_original_hit_scan_and_status_tail(self):callers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
