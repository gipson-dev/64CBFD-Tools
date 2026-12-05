"""Fresh C, object, symbolic, guest, native, caller, fault and relocation checks."""
import unittest
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as source
from tools.tests import game_actor_resource_hit_scan_151becb8_programs as programs
from tools.tests import game_actor_resource_hit_scan_151becb8_proof as proof
from tools.tests import game_actor_resource_hit_scan_151becb8_execution as execution
from tools.tests import game_actor_resource_hit_scan_151becb8_native as native
from tools.tests import game_actor_resource_hit_scan_151becb8_callers as callers
from tools.tests import game_actor_resource_hit_scan_151becb8_faults as faults
from tools.tests import game_actor_resource_hit_scan_151becb8_rebases as rebases
class ResourceHitScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_symbolic_projection_and_effective_controls(self):programs.main();proof.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_and_effective_controls(self):native.main()
    def test_original_84_word_resource_dispatcher(self):callers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
