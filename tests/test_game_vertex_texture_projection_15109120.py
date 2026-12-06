"""Vertex texture projection: symbolic transport, SDK32, render caller, prefixes and relocations."""
import unittest
from tools.experiments import game_vertex_texture_projection_15109120_match as source
from tools.tests import game_vertex_texture_projection_15109120_models as models
from tools.tests import game_vertex_texture_projection_15109120_native as native
from tools.tests import game_vertex_texture_projection_15109120_caller as caller
from tools.tests import game_vertex_texture_projection_15109120_faults as faults
from tools.tests import game_vertex_texture_projection_15109120_rebases as rebases
class VertexTextureProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_01_guest_contract(self):models.main()
    def test_02_native_SDK32(self):native.main()
    def test_03_registered_dispatcher_and_drawing(self):caller.main()
    def test_04_literal_fault_prefixes(self):faults.main()
    def test_05_actual_GNU_rebases(self):rebases.main()
if __name__=='__main__':unittest.main()
