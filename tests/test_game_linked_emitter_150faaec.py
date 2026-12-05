"""Complete linked-emitter source, induction, native and literal qualification."""
import unittest
from tools.experiments import game_linked_emitter_150faaec_match as source
from tools.tests import game_linked_emitter_150faaec_models as models
from tools.tests import game_linked_emitter_150faaec_native as native
from tools.tests import game_linked_emitter_150faaec_connected as connected
from tools.tests import game_linked_emitter_150faaec_dispatcher as dispatcher
from tools.tests import game_linked_emitter_150faaec_faults as faults
from tools.tests import game_linked_emitter_150faaec_rebases as rebases
class LinkedEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_finite_guest(self):models.main()
    def test_02_native_SDK32_profiles_and_controls(self):native.main()
    def test_03_original_connected_helpers(self):connected.main()
    def test_04_original_dispatcher(self):dispatcher.main()
    def test_05_literal_fault_alias_prefixes(self):faults.main()
    def test_06_actual_GNU_relocation_seams(self):rebases.main()
if __name__=='__main__':unittest.main()
