"""Complete scheduling proof, owner, guest, SDK32, caller, faults and relocations."""
import json,unittest
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as source
from tools.tests import game_vertex_uv_oscillator_1511d7bc_models as guest,game_vertex_uv_oscillator_1511d7bc_native as native,game_vertex_uv_oscillator_1511d7bc_caller as caller
from tools.tests import game_vertex_uv_oscillator_1511d7bc_faults as faults,game_vertex_uv_oscillator_1511d7bc_rebases as rebases
class VertexUVOscillatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_closed_proof_and_owner(self):
        proof=json.loads((source.O/'closed-scheduling-proof-v43.json').read_bytes());controls=json.loads((source.O/'proof-controls-v44.json').read_bytes());owner=json.loads((source.O/'objects-qualification-v46.json').read_bytes())
        self.assertEqual(proof['guards'],60);self.assertEqual(proof['phase']['unsigned_byte_cases'],256);self.assertEqual(len(controls['effective_controls']),8)
        self.assertTrue(proof['loop']['all_o32_preserved_GPRs_SP_RA_equal_at_return']);self.assertFalse(proof['phase']['FP_rewrite_or_commutation']);self.assertEqual(owner['whole_raw_and_padded_neighbors_fixed'],83)
    def test_02_guest(self):guest.fp.main();guest.main()
    def test_03_native(self):native.main()
    def test_04_complete_caller(self):caller.main()
    def test_05_fault_prefixes(self):faults.main()
    def test_06_GNU_links(self):rebases.main()
if __name__=='__main__':unittest.main()
