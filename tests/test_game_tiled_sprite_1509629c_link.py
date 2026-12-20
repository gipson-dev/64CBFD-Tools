"""Verify the unguarded sprite draft with the paired UV compilation rule."""
import unittest

from tools.tests import test_game_tiled_sprite_1509629c_owner as sprite
from tools.tests.game_private_owner_link import PrivateOwnerLink


class SpriteLink(PrivateOwnerLink, unittest.TestCase):
    study = sprite
    entry = sprite.tiled_sprite_trace.ENTRY
    neighbors = 18
    direct = 189
    old_size = 422 * 4 if sprite.DIVISION in sprite.SOURCE.read_text() else 28

    def private_ledger(self, ledger):
        # Exercise both raw drafts even after installing the guarded owner.
        marker = ',' + sprite.NAME + ','
        self.assertEqual(ledger.count(marker), 199 if self.old_size == 1688 else 0)
        return ''.join(line for line in ledger.splitlines(True) if marker not in line)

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
    direct = 202

    def proposed_source(self):
        return sprite.proposed(sprite.SOURCE.read_text(), sprite.DIVISION)


class ScheduledSpriteLink(SpriteLink):
    """Rebuild the production ledger and check the independent schedule."""

    def private_ledger(self, ledger):
        self.assertEqual(ledger.count(',' + sprite.NAME + ','), 199)
        return ledger

    def proposed_source(self):
        source = sprite.SOURCE.read_text()
        self.assertIn(sprite.DIVISION, source)
        return source

    def check_image(self, before, linked):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        from tools.tests.game_tiled_sprite_1509629c_schedule import schedule

        self.assertEqual(before, linked)
        offset = elf_slot_offset(linked, self.entry, self.slot_size)
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_paired_ground_constructor_match import payload
        import struct
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory(dir=sprite.ROOT / 'conker/build') as tmp:
            obj, _ = compile_owner(sprite.ROOT, Path(tmp), self.proposed_source(), 'sprite')
            raw, refs = payload(obj, sprite.NAME)
        self.assertEqual(list(refs), [1080])
        raw = bytearray(raw)
        struct.pack_into('>I', raw, 1080, 0x0C000000 | ((sprite.tiled_sprite_trace.LOAD_TILE >> 2) & 0x3FFFFFF))
        retail = (sprite.ROOT / 'conker/conker.us.bin').read_bytes()[0xC374C:0xC3DE4]
        self.assertEqual(schedule(raw), retail)
        self.assertEqual(linked[offset:offset + self.slot_size], retail)
