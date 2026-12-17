"""Check the two directional depth scans and their retail caller."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class DepthScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: row[1] for _, n, row, _ in symbol_rows(cls.image) if n}

    def retail(self, start, size):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(start)
            data = rom.read(size)
        self.assertEqual(len(data), size)
        return data

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_depth_scan_words(self):
        expected = self.retail(0x158668, 900)
        self.assertEqual(self.linked(0x1512B1B8, 900), expected)
        obj = self.root / 'build/src/game/generated_157840.c.o'
        data, refs = payload(obj, 'func_1512B1B8')
        self.assertEqual(len(refs), 18)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>225I', expected))

        for index in (129, 204):
            self.assertEqual(refs[4 * index], [('R_MIPS_26', 'func_1512B630')])
        for index, kind in ((3, 'R_MIPS_HI16'), (4, 'R_MIPS_LO16')):
            self.assertEqual(refs[4 * index], [(kind, 'D_800A3678')])

    def test_depth_scan_caller(self):
        # The original caller loads the column in the delay slot.
        self.assertEqual(self.retail(0x15841C, 8), bytes.fromhex('0D44AC6E 8FA5006C'))
        self.assertEqual(self.linked(0x800A3678, 4), struct.pack('>f', 0.05))
        self.assertEqual(self.linked(0x80089630, 64), self.retail(0x22E0F0, 64))

    def test_depth_scan_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512B1B8']
        self.assertEqual(len(rows), 48)
        for i, kind in enumerate(('R_MIPS_HI16', 'R_MIPS_LO16')):
            row = rows[i]
            self.assertEqual(int(row['offset'], 0), 12 + 4 * i)
            self.assertEqual(row['expected'], row['replacement'])
            self.assertEqual(row['expected_relocations'], kind + ':.rodata')
            self.assertEqual(row['replacement_relocations'], kind + ':D_800A3678')

        # Both loops move two arguments ahead of the bounds test and put
        # the last stack argument in the delay slot of the transition call.
        order = list(range(225))
        for base in (0, 75):
            order[base + 81:base + 96] = [base + 94, base + 95, *range(base + 81, base + 94)]
            setup = (124, 122, 125, 126, 127, 128, 130, 129, 123)
            order[base + 122:base + 131] = [base + j for j in setup]
        indices = [i for i, source in enumerate(order) if source != i]
        self.assertEqual([int(r['offset'], 0) for r in rows[2:]], [4 * i for i in indices])
        original = {i: int(r['expected'], 0) for i, r in zip(indices, rows[2:])}
        for i, row in zip(indices, rows[2:]):
            word = original[order[i]]
            if i in (88, 163):
                self.assertEqual(word, 0x45020030)
                word -= 2
            self.assertEqual(int(row['replacement'], 0), word)
            self.assertEqual(self.retail(0x158668 + 4 * i, 4), struct.pack('>I', word))
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
        for row in rows:
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['omit'], 'false')
