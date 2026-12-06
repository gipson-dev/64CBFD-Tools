"""Linked actor timer effects: bytes, native SDK32, original caller window, faults and rebases."""
import unittest
from tools.experiments import game_linked_timer_150dfefc_match as source
from tools.tests import game_linked_timer_150dfefc_models as models
from tools.tests import game_linked_timer_150dfefc_native as native
from tools.tests import game_linked_timer_150dfefc_caller as caller
from tools.tests import game_linked_timer_150dfefc_faults as faults
from tools.tests import game_linked_timer_150dfefc_rebases as rebases
from tools.tests import game_linked_timer_150dfefc_abi_owner as abi_owner
class LinkedTimerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_caller_window(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
    def test_06_unmatched_helper_ABI_owner(self):abi_owner.main()
if __name__=='__main__':unittest.main()
