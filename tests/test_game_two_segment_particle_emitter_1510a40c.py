"""Closed ABI proof/owner, guest, SDK32, complete lifecycle, faults and GNU links."""
import json,unittest
from tools.experiments import game_two_segment_particle_emitter_1510a40c_match as source
from tools.tests import game_two_segment_particle_emitter_1510a40c_models as guest,game_two_segment_particle_emitter_1510a40c_native as native,game_two_segment_particle_emitter_1510a40c_caller as caller
from tools.tests import game_two_segment_particle_emitter_1510a40c_faults as faults,game_two_segment_particle_emitter_1510a40c_rebases as rebases
class TwoSegmentParticleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_proof_and_owner(self):
        proof=json.loads((source.O/'closed-proof-v16.json').read_bytes());owner=json.loads((source.O/'objects-qualification-v17.json').read_bytes())
        self.assertEqual(proof['guards'],4);self.assertEqual(len(proof['effective_controls']),5)
        self.assertTrue(proof['selector_pair_symbolic_all_32_bit_inputs']);self.assertTrue(proof['raw_null_matrix_return_difference_only_o32_caller_saved_A1']);self.assertEqual(owner['whole_raw_and_padded_neighbors_fixed'],9)
    def test_02_guest(self):guest.fp.main();guest.main()
    def test_03_native(self):native.main()
    def test_04_complete_dispatcher(self):caller.main()
    def test_05_fault_prefixes(self):faults.main()
    def test_06_GNU_links(self):rebases.main()
if __name__=='__main__':unittest.main()
