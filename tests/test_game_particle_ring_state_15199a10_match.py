"""Whole-owner literal binding, actual C contracts and exact complete image."""
import unittest
from tools.experiments import game_particle_ring_state_15199a10_match as context
class ParticleRingStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def test_01_complete_owner_profile_and_literal_controls(self):
        from tools.tests import game_particle_ring_state_15199a10_match_binder as binder
        binder.main()
    def test_02_guest_ring_callbacks_and_original_parent(self):
        from tools.tests import game_particle_ring_state_15199a10_match_guest as guest
        guest.main()
    def test_03_native32_typed_providers_and_effective_controls(self):
        from tools.tests import game_particle_ring_state_15199a10_match_native as native
        native.main()
    def test_04_source_guards_GNU_rebases_and_faults(self):
        from tools.tests import game_particle_ring_state_15199a10_match_objects as objects
        objects.main()
    def test_05_actual_Make_and_complete_image(self):
        from tools.tests import game_particle_ring_state_15199a10_match_images as images
        images.main()
if __name__=='__main__':unittest.main()
