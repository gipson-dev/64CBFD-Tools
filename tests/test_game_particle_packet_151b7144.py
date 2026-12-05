"""Complete actor emitter: bytes, SDK32, original parent/factory, faults and relocations."""
import unittest
from tools.experiments import game_particle_packet_151b7144_match as source
from tools.tests import game_particle_packet_151b7144_models as models
from tools.tests import game_particle_packet_151b7144_native as native
from tools.tests import game_particle_packet_151b7144_caller as caller
from tools.tests import game_particle_packet_151b7144_helpers as helpers
from tools.tests import game_particle_packet_151b7144_faults as faults
from tools.tests import game_particle_packet_151b7144_rebases as rebases
class ParticlePacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_packet(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_complete_parent(self):caller.main()
    def test_04_original_factory_copy(self):helpers.main()
    def test_05_literal_fault_prefixes(self):faults.main()
    def test_06_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
