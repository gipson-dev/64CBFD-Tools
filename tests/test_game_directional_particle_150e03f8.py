"""Directional particle: bytes, native SDK32, original caller window, faults and rebases."""
import unittest
from tools.experiments import game_directional_particle_150e03f8_match as source
from tools.tests import game_directional_particle_150e03f8_models as models
from tools.tests import game_directional_particle_150e03f8_native as native
from tools.tests import game_directional_particle_150e03f8_caller as caller
from tools.tests import game_directional_particle_150e03f8_faults as faults
from tools.tests import game_directional_particle_150e03f8_rebases as rebases
class DirectionalParticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_original_caller_window(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
