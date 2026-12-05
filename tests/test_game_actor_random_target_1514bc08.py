"""Fresh complete source, object, guest, native, helper and caller gates."""
import unittest
from tools.experiments import game_actor_random_target_1514bc08_match as source
from tools.tests import game_actor_random_target_1514bc08_programs as programs
from tools.tests import game_actor_random_target_1514bc08_execution as execution
from tools.tests import game_actor_random_target_1514bc08_native as native
from tools.tests import game_actor_random_target_1514bc08_callers as callers
from tools.tests import game_actor_random_target_1514bc08_helpers as helpers
from tools.tests import game_actor_random_target_1514bc08_faults as faults
from tools.tests import game_actor_random_target_1514bc08_rebases as rebases
class RandomTargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_guarded_retail_words_and_bindings(self):programs.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_live_sequence_and_controls(self):native.main()
    def test_both_complete_original_callers(self):callers.main()
    def test_original_64bit_RNG_helpers(self):helpers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
