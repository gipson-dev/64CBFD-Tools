"""Literal source/owner, SDK32, complete producer, second interface, faults and GNU links."""
import unittest
from tools.experiments import game_sampled_sprite_emitter_15109c20_match as source
from tools.tests import game_sampled_sprite_emitter_15109c20_models as guest,game_sampled_sprite_emitter_15109c20_native as native,game_sampled_sprite_emitter_15109c20_caller as caller
from tools.tests import game_sampled_sprite_emitter_15109c20_second_caller as second,game_sampled_sprite_emitter_15109c20_faults as faults,game_sampled_sprite_emitter_15109c20_rebases as rebases
class SampledSpriteEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): source.prepare_run()
    def test_01_guest(self): guest.fp.main();guest.main()
    def test_02_native(self): native.main()
    def test_03_complete_caller(self): caller.main()
    def test_04_second_caller_window(self): second.main()
    def test_05_fault_prefixes(self): faults.main()
    def test_06_GNU_links(self): rebases.main()
if __name__=='__main__': unittest.main()
