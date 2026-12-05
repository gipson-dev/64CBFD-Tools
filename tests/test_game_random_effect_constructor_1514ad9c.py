"""Fresh complete source, object, guest, native, RNG and caller gates."""
import unittest
from tools.experiments import game_random_effect_constructor_1514ad9c_match as source
from tools.tests import game_random_effect_constructor_1514ad9c_programs as programs
from tools.tests import game_random_effect_constructor_1514ad9c_execution as execution
from tools.tests import game_random_effect_constructor_1514ad9c_native as native
from tools.tests import game_random_effect_constructor_1514ad9c_callers as callers
from tools.tests import game_random_effect_constructor_1514ad9c_helpers as helpers
from tools.tests import game_random_effect_constructor_1514ad9c_faults as faults
from tools.tests import game_random_effect_constructor_1514ad9c_rebases as rebases
class RandomConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_guarded_retail_words_and_bindings(self):programs.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_live_sequence_and_controls(self):native.main()
    def test_complete_original_and_repaired_C_caller(self):callers.main()
    def test_original_64bit_RNG_helpers(self):helpers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
