"""Verify camera radius adjustment and its two retail call sites."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraRadiusTests(unittest.TestCase):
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

    def test_camera_words(self):
        expected = self.retail(0x1596BC, 624)
        self.assertEqual(self.linked(0x1512C20C, 624), expected)
        obj = self.root / 'build/src/game/generated_157840.c.o'
        data, refs = payload(obj, 'func_1512C20C')
        self.assertEqual(len(refs), 16)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>156I', expected))

    def test_camera_caller(self):
        # The caller is still a placeholder. Check the original JAL and its
        # argument in the delay slot, without claiming the caller matches.
        self.assertEqual(self.retail(0x150114, 4), bytes.fromhex('00808025'))
        for pc in (0x15122FE4, 0x15123010):
            pair = self.retail(pc - 0x15000000 + 0x2D4B0, 8)
            self.assertEqual(pair, bytes.fromhex('0D44B083 02002025'))
            self.assertEqual(self.symbols['func_1512C20C'], 0x10000000 | ((int.from_bytes(pair[:4], 'big') & 0x3FFFFFF) << 2))

    def test_camera_guards(self):
        # Reconstruct the scheduling changes from the guarded compiler words.
        order = list(range(155))
        order[6:18] = [17, *range(6, 17)]
        order[19:21] = [20, 19]
        order[23:25] = [24, 23]
        order[31:37] = [33, 31, 32, 36, 34, 35]
        order[38:41] = [40, 38, 39]
        order[141:144] = [143, 142, 141]
        order[148:150] = [149, 148]
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512C20C']
        indices = [i for i, source in enumerate(order) if i != source or i == 29]
        self.assertEqual([int(r['offset'], 0) for r in rows], [i * 4 for i in indices])
        original = {i: int(r['expected'], 0) for i, r in zip(indices, rows)}
        self.assertEqual(original[29], 0x4502006C)
        for i, row in zip(indices, rows):
            word = original[order[i]] + int(i == 29)
            self.assertEqual(int(row['replacement'], 0), word)
            self.assertEqual(self.retail(0x1596BC + 4 * (i + int(i > 31)), 4), struct.pack('>I', word))
            self.assertEqual(row['insert_after'], '0x00000000' if i == 31 else '')
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertEqual(row['omit'], 'false')
        self.assertEqual(self.retail(0x1596BC + 32 * 4, 4), bytes(4))
