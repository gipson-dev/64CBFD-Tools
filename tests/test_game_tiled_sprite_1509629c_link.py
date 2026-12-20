"""Verify the unguarded sprite draft with the paired UV compilation rule."""
import unittest

from tools.tests import test_game_tiled_sprite_1509629c_owner as sprite
from tools.tests.game_private_owner_link import PrivateOwnerLink


class SpriteLink(PrivateOwnerLink, unittest.TestCase):
    study = sprite
    entry = sprite.tiled_sprite_trace.ENTRY
    neighbors = 18
    direct = 189
    old_size = 28
    slot_size = body_size = 422 * 4
    body_hash = sprite.BOUND_SHA256
    make_args = ()
    recipe_marker = '--function-object func_15094AB8=build/src/game/generated_C1D70.c.o.paired.compact'

    def check_extra(self, linked):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        offset = elf_slot_offset(linked, self.entry, self.slot_size)
        body = linked[offset:offset + self.slot_size]
        rom = (sprite.ROOT / "conker/conker.us.bin").read_bytes()
        retail = rom[0xC374C:0xC3DE4]
        self.assertEqual(body[1080:1084], retail[1080:1084])
        self.assertEqual(sum(body[i:i+4] == retail[i:i+4] for i in range(0, self.body_size, 4)), self.direct)


class DivisionLink(SpriteLink):
    body_size = 421 * 4
    body_hash = sprite.DIVISION_SHA256
    direct = 200

    def proposed_source(self):
        return sprite.proposed(sprite.SOURCE.read_text(), sprite.DIVISION)
