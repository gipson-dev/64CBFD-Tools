"""Check the actor travel, script preset and both callback sites."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ActorTravelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_142560.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151179BC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_without_guards(self):
        self.assertEqual(len(self.raw), 896)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x144E6C)
            self.assertEqual(self.linked(0x151179BC, 896), rom.read(896))
            rom.seek(0x247A9C)
            self.assertEqual(self.linked(0x800A2FDC, 24), rom.read(24))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_151179BC' for r in csv.reader(f)))

    def test_travel_preset_and_dispatch(self):
        preset = self.linked(0x80088C90 + 70 * 12, 12)
        self.assertEqual(preset, struct.pack('>III', 0x151179BC, 0, 0))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x22DA98)
            self.assertEqual(preset, rom.read(12))
            rom.seek(0xCC06C)
            self.assertEqual(self.linked(0x1509EBBC, 88), rom.read(88))
        for site in (0x15113EE8, 0x15113FC0):
            self.assertEqual(self.linked(site - 8, 16),
                             struct.pack('>4I', 0x8E190038, 0x02002025, 0x0320F809, 0))

    def test_distance_and_rotation_helpers(self):
        self.assertEqual(len(self.refs), 21)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150AD9A0'] + ['cosf', 'sinf'] * 3)
        self.assertEqual(self.linked(0x800A2FDC, 24), struct.pack('>6f', *([0.01745329238474369] * 6)))
