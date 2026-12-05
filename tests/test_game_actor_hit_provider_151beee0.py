"""Fresh semantic C, guarded object, guest, native, caller and relocation checks."""
import unittest
from tools.experiments import game_actor_hit_provider_151beee0_match as source
from tools.tests import game_actor_hit_provider_151beee0_programs as programs
from tools.tests import game_actor_hit_provider_151beee0_execution as execution
from tools.tests import game_actor_hit_provider_151beee0_native as native
from tools.tests import game_actor_hit_provider_151beee0_callers as callers
from tools.tests import game_actor_hit_provider_151beee0_faults as faults
from tools.tests import game_actor_hit_provider_151beee0_rebases as rebases
class ActorHitProviderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_closed_operation_projection_and_bindings(self):programs.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_and_effective_controls(self):native.main()
    def test_original_caller_windows_and_result_use(self):callers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
