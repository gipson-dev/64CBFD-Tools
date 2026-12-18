"""Check quadratic fade creation, retail callers and parameter block."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class QuadraticFadeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_15D730.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15131EE4')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_retail_callers_and_fade_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for site in (0x564C0, 0x5656C):
                rom.seek(site)
                self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0D44C7B9, 0x00003825))
            rom.seek(0x15F394)
            self.assertEqual(self.linked(0x15131EE4, 187 * 4), rom.read(187 * 4))

    def test_fade_allocation_and_payload_copy(self):
        self.assertEqual(len(self.raw), 186 * 4)
        self.assertEqual(len(self.refs), 12)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150ADA68', 'func_150ADA68', 'func_150ADA20',
                                 'func_150ADA20', 'func_15130280', 'memcpy'])
        words = struct.unpack('>186I', self.raw)
        self.assertEqual(words[175:178], (0x244400A8, 0x27A5002C, 0x24060014))

    def test_unguarded_fade_constants(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15131EE4' in row for row in csv.reader(ledger)))
        self.assertEqual(self.linked(0x800A3850, 4), struct.pack('>I', 0x44149F5C))
        self.assertEqual(self.linked(0x800A5480, 12), bytes(12))
