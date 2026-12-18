"""Check elevated contact effects, dispatch table and fallback."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ElevatedContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_EC420.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150C0648')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_selector_fourteen_and_full_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            self.assertEqual(self.linked(0x8008996C, 4), struct.pack('>I', 0x150C0648))
            rom.seek(0x1604BC)
            self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0320F809, 0xE7A80010))
            rom.seek(0x160E2C)
            self.assertEqual(self.linked(0x1513397C, 60), rom.read(60))
            rom.seek(0xEDAF8)
            self.assertEqual(self.linked(0x150C0648, 218 * 4), rom.read(218 * 4))

    def test_effect_helpers_and_fallback(self):
        self.assertEqual(len(self.raw), 215 * 4)
        self.assertEqual(len(self.refs), 22)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150ADA68', 'func_15150400', 'func_15153634', 'func_15133B98'])

    def test_constants_and_guard_ledger(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_150C0648' in row for row in csv.reader(ledger)))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for offset, size in [(0x10C, 4), (0x194, 32)]:
                rom.seek(0x244AC0 + offset)
                self.assertEqual(self.linked(0x800A0000 + offset, size), rom.read(size))
