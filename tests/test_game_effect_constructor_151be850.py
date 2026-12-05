"""Pinned raw semantic C, exact guarded output and complete interface gates."""
import unittest
from tools.experiments import game_effect_constructor_151be850_match as source
from tools.tests import game_effect_constructor_151be850_programs as programs
from tools.tests import game_effect_constructor_151be850_execution as execution
from tools.tests import game_effect_constructor_151be850_native as native
from tools.tests import game_effect_constructor_151be850_callers as callers
from tools.tests import game_effect_constructor_151be850_faults as faults
from tools.tests import game_effect_constructor_151be850_rebases as rebases
from tools.tests import game_effect_constructor_151be850_proof as proof
class EffectConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_guarded_retail_words_and_bindings(self):programs.main()
    def test_symbolic_arbitrary_byte_correspondence(self):proof.main()
    def test_guest_complete_contract(self):execution.main()
    def test_native_SDK32_and_effective_controls(self):native.main()
    def test_full_C_caller_and_both_other_call_windows(self):callers.main()
    def test_literal_access_and_sparse_boundaries(self):faults.main()
    def test_GNU_relocation_carry_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
