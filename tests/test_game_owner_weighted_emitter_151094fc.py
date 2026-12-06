"""Weighted emitter: closed address proof, SDK32, complete lifecycle, faults and GNU links."""
import unittest
from tools.experiments import game_owner_weighted_emitter_151094fc_match as source
from tools.tests import game_owner_weighted_emitter_151094fc_guest as guest
from tools.tests import game_owner_weighted_emitter_151094fc_native as native
from tools.tests import game_owner_weighted_emitter_151094fc_caller as caller
from tools.tests import game_owner_weighted_emitter_151094fc_faults as faults
from tools.tests import game_owner_weighted_emitter_151094fc_rebases as rebases
class OwnerWeightedEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):guest.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_complete_lifecycle_caller(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
