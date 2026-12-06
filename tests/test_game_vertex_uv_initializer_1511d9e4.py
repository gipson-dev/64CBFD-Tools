"""Register proof and owner, guest, SDK32, complete caller, faults and GNU links."""
import json,unittest
from tools.experiments import game_vertex_uv_initializer_1511d9e4_match as source
from tools.tests import game_vertex_uv_initializer_1511d9e4_models as guest,game_vertex_uv_initializer_1511d9e4_native as native,game_vertex_uv_initializer_1511d9e4_caller as caller
from tools.tests import game_vertex_uv_initializer_1511d9e4_faults as faults,game_vertex_uv_initializer_1511d9e4_rebases as rebases
class VertexUVInitializerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_closed_proof_and_owner(self):
        proof=json.loads((source.O/'closed-register-proof-v24.json').read_bytes());owner=json.loads((source.O/'objects-qualification-v30.json').read_bytes())
        self.assertEqual(proof['guards'],57);self.assertEqual(len(proof['effective_proof_controls']),4)
        self.assertTrue(proof['all_o32_preserved_GPRs_SP_RA_equal_at_return']);self.assertTrue(proof['actual_complete_original_caller_ignores_volatile_return_registers']);self.assertEqual(owner['whole_raw_and_padded_neighbors_fixed'],83)
    def test_02_guest(self):guest.fp.main();guest.main()
    def test_03_native(self):native.main()
    def test_04_complete_caller(self):caller.main()
    def test_05_fault_prefixes(self):faults.main()
    def test_06_GNU_links(self):rebases.main()
if __name__=='__main__':unittest.main()
