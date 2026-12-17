"""Verify the trail renderer, selector 10 and register-only adjustments."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class TrailRendererTests(unittest.TestCase):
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

    def test_trail_words(self):
        expected = self.retail(0x1E9F40, 1932)
        self.assertEqual(self.linked(0x151BCA90, 1932), expected)
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BCA90')
        self.assertEqual(len(refs), 13)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>483I', expected))

    def test_trail_caller(self):
        self.assertEqual(self.linked(0x15147C4C, 208), self.retail(0x1750FC, 208))
        self.assertEqual(self.linked(0x15147CF8, 4), bytes.fromhex('0320F809'))
        table = self.linked(0x8008A2A4, 76)
        self.assertEqual(table, self.retail(0x22ED64, 76))
        self.assertEqual(struct.unpack_from('>I', table, 10 * 4)[0], 0x151BCA90)

    def test_trail_guards(self):
        # Each tuple names the field shift, compiler register and retail register.
        changes = {
            24: [(16, 6, 25)], 27: [(16, 6, 25), (11, 25, 14)], 28: [(21, 25, 14)],
            31: [(16, 14, 15)], 33: [(21, 14, 15)], 38: [(16, 15, 24)],
            40: [(16, 24, 25)], 41: [(16, 25, 14)], 42: [(16, 15, 24)],
            43: [(16, 25, 14)], 44: [(16, 24, 25)], 56: [(16, 14, 15)],
            57: [(16, 14, 15)], 437: [(11, 2, 3)], 438: [(21, 2, 3)], 439: [(21, 2, 3)],
        }
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_151BCA90']
        self.assertEqual([int(r['offset'], 0) for r in rows], [4 * i for i in changes])
        for row, index in zip(rows, changes):
            word = int(row['expected'], 0)
            for shift, old, new in changes[index]:
                self.assertEqual((word >> shift) & 31, old)
                word ^= (old ^ new) << shift
            self.assertEqual(word, int(row['replacement'], 0))
            self.assertEqual(struct.pack('>I', word), self.retail(0x1E9F40 + index * 4, 4))
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'])
