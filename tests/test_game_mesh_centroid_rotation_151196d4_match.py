"""Mesh grouping and rotation with original providers and a complete image."""
import unittest
from tools.experiments import game_mesh_centroid_rotation_151196d4_match as context
class MeshCentroidTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_full_parent_ABI(self):
        from tools.tests import game_mesh_centroid_rotation_151196d4_match_abi as test
        test.main()
    def test_02_guest_and_real_providers(self):
        from tools.tests import game_mesh_centroid_rotation_151196d4_match_guest as test
        test.main()
    def test_03_original_caller_and_guest_aliases(self):
        from tools.tests import game_mesh_centroid_rotation_151196d4_match_caller as test
        test.main()
    def test_04_native32_and_effective_controls(self):
        from tools.tests import game_mesh_centroid_rotation_151196d4_match_native as test
        test.main()
    def test_05_padders_rebases_guards_and_faults(self):
        from tools.tests import game_mesh_centroid_rotation_151196d4_match_objects as test
        test.main()
    def test_06_actual_Make_and_complete_image(self):
        from tools.tests import game_mesh_centroid_rotation_151196d4_match_images as test
        test.main()
if __name__=='__main__':unittest.main()
