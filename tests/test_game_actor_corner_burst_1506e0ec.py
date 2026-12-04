"""Fresh original/raw/normalized symbolic, guest, native and relocation gates."""
import unittest
from tools.experiments import game_actor_corner_burst_1506e0ec_match as source
from tools.tests import game_actor_corner_burst_1506e0ec_programs as programs
from tools.tests import game_actor_corner_burst_1506e0ec_proof_controls as controls
from tools.tests import game_actor_corner_burst_1506e0ec_execution as execution
from tools.tests import game_actor_corner_burst_1506e0ec_native as native
from tools.tests import game_actor_corner_burst_1506e0ec_callers as callers
from tools.tests import game_actor_corner_burst_1506e0ec_faults as faults
from tools.tests import game_actor_corner_burst_1506e0ec_rebases as rebases
class CornerBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_symbolic_projection_and_effective_controls(self):programs.main();controls.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_aliasing_and_controls(self):native.main()
    def test_parent_and_original_bridges(self):callers.main()
    def test_literal_fault_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
