"""Closed source match, two native contracts, complete caller, faults and GNU links."""
import unittest
from tools.experiments import game_sampled_burst_emitter_15109848_match as source
from tools.tests import game_sampled_burst_emitter_15109848_guest as guest,game_sampled_burst_emitter_15109848_native as native,game_sampled_burst_emitter_15109848_producer_native as producer
from tools.tests import game_sampled_burst_emitter_15109848_caller as caller,game_sampled_burst_emitter_15109848_faults as faults,game_sampled_burst_emitter_15109848_rebases as rebases
class SampledBurstEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest(self):guest.main()
    def test_02_native_child(self):native.main()
    def test_03_native_producer(self):producer.main()
    def test_04_complete_caller(self):caller.main()
    def test_05_fault_prefixes(self):faults.main()
    def test_06_GNU_links(self):rebases.main()
if __name__=='__main__':unittest.main()
