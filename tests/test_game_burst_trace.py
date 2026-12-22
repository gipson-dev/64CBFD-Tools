"""Verify the actor burst, three point samples and optional trace."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class BurstTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_12C1E0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150FF840')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_constants(self):
        self.assertEqual(len(self.raw), 812)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12CCF0)
            self.assertEqual(self.linked(0x150FF840, 812), rom.read(812))
            rom.seek(0x246C30)
            self.assertEqual(self.linked(0x800A2170, 44), rom.read(44))

    def test_constant_relocations_only(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.reader(f) if r[1] == 'func_150FF840']
        # Three named scale factors precede four offsets from the pool base.
        self.assertEqual(rows, [])
        pairs = ((0x074, 0x078), (0x088, 0x08C), (0x0B4, 0x0B8),
                 (0x18C, 0x19C), (0x1A0, 0x1A4), (0x1A8, 0x1AC), (0x26C, 0x298))
        for index, (hi, lo) in enumerate(pairs):
            symbol = f'D_{0x800A2170 + 4 * index:08X}' if index < 3 else 'D_800A2170'
            self.assertEqual(self.refs[hi], [('R_MIPS_HI16', symbol)])
            self.assertEqual(self.refs[lo], [('R_MIPS_LO16', symbol)])
            self.assertEqual(struct.unpack_from('>H', self.raw, lo + 2)[0],
                             0 if index < 3 else 4 * index)

    def test_six_point_constant_bindings(self):
        obj = self.root / 'build/src/game/generated_12C1E0.c.o'
        raw, refs = payload(obj, 'func_150FF474')
        self.assertEqual(len(raw), 576)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12C924)
            self.assertEqual(self.linked(0x150FF474, 576), rom.read(576))
            rom.seek(0x246BE4)
            self.assertEqual(self.linked(0x800A2124, 12), rom.read(12))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150FF474']
        pairs = ((0xE4, 0xE8), (0xEC, 0xF0), (0x104, 0x114))
        self.assertCountEqual([int(r['offset'], 16) for r in rows],
                              [offset for pair in pairs for offset in pair])
        for index, (hi, lo) in enumerate(pairs):
            symbol = f'D_{0x800A2124 + index * 4:08X}'
            self.assertEqual(refs[hi], [('R_MIPS_HI16', symbol)])
            self.assertEqual(refs[lo], [('R_MIPS_LO16', symbol)])
        for row in rows:
            offset = int(row['offset'], 16)
            kind, symbol = refs[offset][0]
            self.assertEqual(row['expected_relocations'], kind + ':.rodata')
            self.assertEqual(row['replacement_relocations'], kind + ':' + symbol)
            self.assertEqual(int(row['expected'], 16) & 0xffff0000, int(row['replacement'], 16))

    def test_callers_and_effect_order(self):
        for site in (0x15071458, 0x15071494, 0x150714D0):
            self.assertEqual(self.linked(site, 4), struct.pack('>I', 0x0D43FE10))
        self.assertEqual(len(self.refs), 36)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_' + x for x in (
            '150FFCC8', '151D5148', '151D3F14', '150ADA68', '150ADA68',
            '150ADA20', '150ADA20', '150ADA68', '15102B38', '150FFD84',
            '150FFB6C', '150FFB6C', '150FFB6C', '15081690', '15081E78', '150FFC3C')])
