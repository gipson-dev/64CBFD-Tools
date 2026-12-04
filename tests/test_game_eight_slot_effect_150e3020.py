"""Fresh complete constructor, guest, native and four-wrapper qualification."""
import unittest
from tools.experiments import game_eight_slot_effect_150e3020_match as source
from tools.tests import game_eight_slot_effect_150e3020_guest as guest
from tools.tests import game_eight_slot_effect_150e3020_native as native
from tools.tests import game_eight_slot_effect_150e3020_caller as caller

class EightSlotEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_guest_and_fault_prefixes(self):guest.main()
    def test_native_and_effective_controls(self):native.main()
    def test_four_complete_original_wrappers(self):caller.main()

if __name__=='__main__':unittest.main()
