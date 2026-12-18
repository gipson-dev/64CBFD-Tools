"""Check side emitter, random draws and joint selection."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SideEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_11C2B0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150F16DC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_caller_and_full_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x11EB8C)
            self.assertEqual(self.linked(0x150F16DC, 804), rom.read(804))
        self.assertEqual(struct.unpack('>2I', self.linked(0x150744B8, 8)),
                         (0x0D43C5B7, 0x31850001))

    def test_random_draws_and_effect_order(self):
        self.assertEqual(len(self.raw), 201 * 4)
        self.assertEqual(len(self.refs), 34)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15145EA4', 'func_150ADA20', 'func_150ADA20',
                                 'func_151602C0', 'func_150ADA68', 'func_150ADA68',
                                 'func_150ADA20', 'func_150ADA20', 'func_150ADA68',
                                 'func_15102B38'])

    def test_side_tables_and_guard_offsets(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            offsets = [int(row[2], 16) for row in csv.reader(ledger) if 'func_150F16DC' in row]
        self.assertEqual(offsets, [4 * i for i in (17, 19, 23, 24, 53, 56, 60, 61,
                                                  65, 66, 67, 68, 148, 168)])
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x24614C)
            self.assertEqual(self.linked(0x800A168C, 390), rom.read(390))
            rom.seek(0x246358)
            self.assertEqual(self.linked(0x800A1898, 32), rom.read(32))
