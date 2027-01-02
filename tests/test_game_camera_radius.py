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
        # Check each retail call and its argument in the delay slot.
        self.assertEqual(self.retail(0x150114, 4), bytes.fromhex('00808025'))
        for pc in (0x15122FE4, 0x15123010):
            pair = self.retail(pc - 0x15000000 + 0x2D4B0, 8)
            self.assertEqual(pair, bytes.fromhex('0D44B083 02002025'))
            self.assertEqual(self.symbols['func_1512C20C'], 0x10000000 | ((int.from_bytes(pair[:4], 'big') & 0x3FFFFFF) << 2))

    def test_camera_guards(self):
        # Only the two fallback paths swap their final independent stores.
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512C20C']
        self.assertEqual([int(row['offset'], 0) for row in rows], [568, 576, 596, 600])
        words = struct.unpack('>156I', self.retail(0x1596BC, 624))
        for row, other in zip(rows, (144, 142, 150, 149)):
            index = int(row['offset'], 0) // 4
            self.assertEqual(int(row['expected'], 0), words[other])
            self.assertEqual(int(row['replacement'], 0), words[index])
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertEqual(row['omit'], 'false')
            self.assertEqual(row['insert_after'], '')
            self.assertEqual(row['insert_after_relocations'], '')
        self.assertEqual(words[32], 0)
