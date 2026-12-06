"""Complete leaf, object, guest, SDK32, caller, fault and GNU link qualification."""
import json,unittest
from tools.experiments import game_staged_coordinate_transition_1511f4d0_match as source
from tools.tests import game_staged_coordinate_transition_1511f4d0_models as guest,game_staged_coordinate_transition_1511f4d0_native as native,game_staged_coordinate_transition_1511f4d0_caller as caller
from tools.tests import game_staged_coordinate_transition_1511f4d0_faults as faults,game_staged_coordinate_transition_1511f4d0_rebases as rebases
class StagedCoordinateTransitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_complete_leaf_and_owner(self):
        proof=json.loads((source.O/'closed-progress-proof-v14.json').read_bytes());controls=json.loads((source.O/'proof-controls-v15.json').read_bytes());owner=json.loads((source.O/'objects-qualification-v18.json').read_bytes());interface=json.loads((source.O/'interfaces-qualification-v20.json').read_bytes())
        self.assertEqual(proof['terminal_symbolic_paths'],32);self.assertTrue(proof['all_private_reads_initialized']);self.assertTrue(controls['all_nine_controls_rejected']);self.assertEqual(owner['whole_raw_and_padded_neighbors_fixed'],83);self.assertEqual(owner['guards'],105);self.assertEqual(len(interface['caller_sites']),2)
    def test_02_guest(self):guest.fp.main();guest.main()
    def test_03_native(self):native.main()
    def test_04_complete_caller(self):caller.main()
    def test_05_fault_prefixes(self):faults.main()
    def test_06_GNU_links(self):rebases.main()
if __name__=='__main__':unittest.main()
