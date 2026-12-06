"""Closed proof/owner, guest, SDK32, lifecycle dispatcher, faults and GNU links."""
import json,unittest
from tools.experiments import game_owner_matrix_emitter_15109fb8_match as source
from tools.tests import game_owner_matrix_emitter_15109fb8_models as guest,game_owner_matrix_emitter_15109fb8_native as native,game_owner_matrix_emitter_15109fb8_caller as caller
from tools.tests import game_owner_matrix_emitter_15109fb8_faults as faults,game_owner_matrix_emitter_15109fb8_rebases as rebases
class OwnerMatrixEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_proof_and_owner(self):
        proof=json.loads((source.O/'closed-proof-v11.json').read_bytes());owner=json.loads((source.O/'objects-qualification-v13.json').read_bytes())
        self.assertEqual(proof['guards'],8);self.assertEqual(len(proof['effective_controls']),8)
        self.assertTrue(proof['latch_both_boolean_outcomes_symbolic']);self.assertEqual(owner['whole_raw_and_padded_neighbors_fixed'],9)
    def test_02_guest(self):guest.fp.main();guest.main()
    def test_03_native(self):native.main()
    def test_04_complete_dispatcher(self):caller.main()
    def test_05_fault_prefixes(self):faults.main()
    def test_06_GNU_links(self):rebases.main()
if __name__=='__main__':unittest.main()
