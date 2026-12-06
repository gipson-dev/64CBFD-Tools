"""Record-mode registry: complete loop induction, owner, guest, SDK32 and caller checks."""
import json,unittest
from tools.experiments import game_record_mode_registry_1511f990_match as source
from tools.tests import game_record_mode_registry_1511f990_models as guest,game_record_mode_registry_1511f990_native as native,game_record_mode_registry_1511f990_caller as caller,game_record_mode_registry_1511f990_faults as faults,game_record_mode_registry_1511f990_rebases as rebases
class RecordModeRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_induction_and_owner(self):
        p=json.loads((source.O/'closed-phase-proof-v61.json').read_bytes());o=json.loads((source.O/'objects-qualification-v73.json').read_bytes());c=json.loads((source.O/'proof-controls-v63.json').read_bytes())
        self.assertEqual(p['total_partitions'],216);self.assertEqual(len(p['original_covered_words']),162);self.assertEqual(o['guards'],88);self.assertEqual(o['whole_raw_and_padded_neighbors_fixed'],1);self.assertEqual(len(c['effective_controls']),11)
    def test_02_guest(self):guest.fp.main();guest.main()
    def test_03_native(self):native.main()
    def test_04_callers(self):caller.main()
    def test_05_faults(self):faults.main()
    def test_06_relocations(self):rebases.main()
if __name__=='__main__':unittest.main()
