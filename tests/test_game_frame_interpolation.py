"""Check vertex frame interpolation, script preset and both callback sites."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class FrameInterpolationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_142560.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15116EA4')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_without_guards(self):
        self.assertEqual(len(self.raw), 1076)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x144354)
            self.assertEqual(self.linked(0x15116EA4, 1076), rom.read(1076))
            rom.seek(0x247A94)
            self.assertEqual(self.linked(0x800A2FD4, 4), rom.read(4))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_15116EA4' for r in csv.reader(f)))

    def test_frame_preset_and_dispatch(self):
        preset = self.linked(0x80088C90 + 76 * 12, 12)
        self.assertEqual(preset, struct.pack('>III', 0x15116EA4, 0, 0))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x22DAE0)
            self.assertEqual(preset, rom.read(12))
            rom.seek(0xCC06C)
            self.assertEqual(self.linked(0x1509EBBC, 88), rom.read(88))
        for site in (0x15113EE8, 0x15113FC0):
            self.assertEqual(self.linked(site - 8, 16),
                             struct.pack('>4I', 0x8E190038, 0x02002025, 0x0320F809, 0))

    def test_frame_resources_and_transfer(self):
        self.assertEqual(len(self.refs), 10)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['allocate_memory', 'func_10004514'])
        self.assertEqual(self.linked(0x800A2FD4, 4), struct.pack('>f', 1 / 65535))
        data = [symbol for off in sorted(self.refs)
                for kind, symbol in self.refs[off] if kind == 'R_MIPS_HI16']
        self.assertEqual(data, ['D_80089320', 'D_8002AAD0', 'D_800A2FD4', 'D_800BE9C0'])
