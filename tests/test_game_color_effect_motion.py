"""Check the color effect motion callback and its two table entries."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ColorEffectMotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_FA360.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150CD17C')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_without_guards(self):
        self.assertEqual(len(self.raw), 1056)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0xFA62C)
            self.assertEqual(self.linked(0x150CD17C, 1056), rom.read(1056))
            rom.seek(0x24520C)
            self.assertEqual(self.linked(0x800A074C, 8), rom.read(8))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_150CD17C' for r in csv.reader(f)))

    def test_motion_callback_tables(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for table, slot, offset, site in (
                    (0x80089CB8, 19, 0x22E7C4, 0x1513D058),
                    (0x80089D60, 30, 0x22E898, 0x1513D090)):
                pointer = self.linked(table + slot * 4, 4)
                rom.seek(offset)
                self.assertEqual(pointer, rom.read(4))
                self.assertEqual(pointer, struct.pack('>I', 0x150CD17C))
                self.assertEqual(self.linked(site, 8), struct.pack('>II', 0x0320F809, 0))

    def test_falling_motion_helpers(self):
        self.assertEqual(len(self.refs), 12)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['sinf', 'func_151436B4'])
        self.assertEqual(self.linked(0x800A074C, 8), struct.pack('>ff', 1.5707964, 6.2831855))
