"""Fresh original/raw/normalized/native callback qualification."""
import unittest
from tools.experiments import game_startup_motion_1500e8c0_match as source
from tools.tests import game_startup_motion_1500e8c0_guest as guest
from tools.tests import game_startup_motion_1500e8c0_qualification as qualification
from tools.tests import game_startup_motion_1500e8c0_native as native
class StartupMotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_raw_semantics(self):guest.main()
    def test_literal_fault_prefixes_and_table_caller(self):qualification.main()
    def test_native_and_effective_controls(self):native.main()
if __name__=='__main__':unittest.main()
