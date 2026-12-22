"""Check directional burst constants, retail dispatch and draw order."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class DirectionalBurst150FFD84Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_12C1E0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150FFD84')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_full_slot_and_constant_bindings(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12D234)
            self.assertEqual(self.linked(0x150FFD84, 1020), rom.read(1020))
            rom.seek(0x246C4C)
            self.assertEqual(self.linked(0x800A218C, 16), rom.read(16))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.reader(ledger) if len(r) > 1 and r[1] == 'func_150FFD84']
        self.assertEqual(rows, [])
        pairs = ((0x180, 0x184), (0x18C, 0x198), (0x1A0, 0x1A4), (0x1AC, 0x1B0))
        for index, (hi, lo) in enumerate(pairs):
            self.assertEqual(self.refs[hi], [('R_MIPS_HI16', 'D_800A2170')])
            self.assertEqual(self.refs[lo], [('R_MIPS_LO16', 'D_800A2170')])
            self.assertEqual(struct.unpack_from('>H', self.raw, lo + 2)[0], 0x1C + 4 * index)

    def test_retail_caller_and_styles(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12CE64)
            self.assertEqual(rom.read(20), struct.pack('>5I', 0x27A4011C, 0x27A50110,
                                                       0x93A60137, 0x0D43FF61, 0x8FA70138))
        self.assertEqual(self.linked(0x800A2160, 16), struct.pack('>4I', 96, 97, 98, 99))

    def test_burst_draw_order(self):
        self.assertEqual(len(self.refs), 26)
        calls = [sym for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        integer, fraction = 'func_150ADA20', 'func_150ADA68'
        self.assertEqual(calls, [integer, 'func_15145974', integer, integer, integer,
                                 fraction, integer, integer, fraction, 'func_15143794',
                                 fraction, integer, integer, 'func_15130280'])
