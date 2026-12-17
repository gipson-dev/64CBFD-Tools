"""Verify the camera collision probe and floor query."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraCollisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x158FC0)
            cls.words = struct.unpack('>342I', rom.read(1368))

    def test_collision_words(self):
        start = elf_slot_offset(self.image, 0x1512BB10, 1368)
        self.assertEqual(struct.unpack_from('>342I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_157840.c.o'
        data, refs = payload(obj, 'func_1512BB10')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 35)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)
        self.assertEqual(self.words[0], 0x27BDFC58)
        self.assertEqual(self.words[-3:], (0x27BD03A8, 0x03E00008, 0))

    def test_collision_calls(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for pc in (0x15122FEC, 0x15123018):
                rom.seek(pc - 0x15000000 + 0x2D4B0)
                self.assertEqual(rom.read(8), bytes.fromhex('0D44AEC4 02002025'))
        calls = [(0x1512BB10 + 4 * i, 0x10000000 | ((w & 0x3FFFFFF) << 2))
                 for i, w in enumerate(self.words) if w >> 26 == 3]
        self.assertEqual(calls, [
            (0x1512BD48, 0x150495B0), (0x1512BD70, 0x150495B0),
            (0x1512BEBC, 0x15044380), (0x1512C00C, 0x1510E8BC),
            (0x1512C04C, 0x151236D0)])
        start = elf_slot_offset(self.image, 0x800A3688, 12)
        self.assertEqual(self.image[start:start + 12], struct.pack('>3f', .005, .1, -10000))

    def test_collision_schedule(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512BB10']
        patches = {int(r['offset'], 0) // 4: r for r in rows}
        branches = {7, 11, 16, 18, 20, 291, 293, 297, 328}
        self.assertEqual(len(rows), 11)
        self.assertEqual(set(patches), branches | {330, 331})
        for i, row in patches.items():
            self.assertEqual(row['omit'], 'false')
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertEqual(int(row['replacement'], 0), self.words[i])
            if i != 331:
                self.assertFalse(row['insert_after'])
            if i in branches:
                self.assertEqual(int(row['expected'], 0) + 1, self.words[i])
                self.assertIn(i + 1 + (self.words[i] & 65535), (333, 334, 335))
        # Move the floor correction before the branch and leave its delay slot empty.
        self.assertEqual(int(patches[331]['insert_after'], 0), 0)
        self.assertEqual(self.words[330:333], (0xE60002FC, 0x10000003, 0))
        for i in (330, 331):
            self.assertEqual(int(patches[i]['expected'], 0), self.words[661 - i])
