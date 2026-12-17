"""Verify the target heading calculation and camera dispatch."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class TargetHeadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x14F620)
            cls.words = struct.unpack('>180I', rom.read(720))

    def test_heading_words(self):
        start = elf_slot_offset(self.image, 0x15122170, 720)
        self.assertEqual(struct.unpack_from('>180I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_14F580.c.o'
        data, refs = payload(obj, 'func_15122170')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 21)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words[:177])
        self.assertEqual(self.words[0], 0x27BDFFD0)
        self.assertEqual(self.words[-3:], (0, 0, 0))


        self.assertEqual(self.words[174:177], (0x27BD0030, 0x03E00008, 0))

    def test_heading_calls(self):
        caller = elf_slot_offset(self.image, 0x1512847C, 8)
        self.assertEqual(struct.unpack_from('>2I', self.image, caller), (0x0D44885C, 0))
        calls = [(i, 0x10000000 | ((w & 0x03FFFFFF) << 2))
                 for i, w in enumerate(self.words) if w >> 26 == 3]
        self.assertEqual(calls, [
            (10, 0x15122980), (21, 0x15125330), (27, 0x15122980), (46, 0x15122980),
            (52, 0x15048C30), (123, 0x15049688), (137, 0x15049688), (148, 0x15049688),
            (155, 0x1512A390), (157, 0x15123A54), (159, 0x1512E140),
            (165, 0x15123A54), (170, 0x1512E140)])

    def test_no_word_patches(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_15122170' for row in csv.DictReader(ledger)))
