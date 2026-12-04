"""Fresh direct-C owner, guest, native and original callback qualification."""
import unittest
from tools.experiments import game_owner_sine_color_150f0e48_match as source
from tools.tests import game_owner_sine_color_150f0e48_guest as guest
from tools.tests import game_owner_sine_color_150f0e48_native as native
from tools.tests import game_owner_sine_color_150f0e48_caller as caller

class OwnerSineColorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source.prepare_run()

    def test_guest_and_literal_fault_prefixes(self):
        guest.main()

    def test_native_and_effective_controls(self):
        native.main()

    def test_original_indirect_caller(self):
        caller.main()

if __name__ == '__main__':
    unittest.main()
