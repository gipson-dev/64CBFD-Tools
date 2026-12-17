"""Verify the single-precision arcsine helper and its input tables."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraAsinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x760E0)
            cls.words = struct.unpack('>188I', rom.read(752))

    def test_asin_words(self):
        start = elf_slot_offset(self.image, 0x15048C30, 752)
        self.assertEqual(struct.unpack_from('>188I', self.image, start), self.words)
        obj = self.root / 'build/src/game_75FC0.c.o'
        data, refs = payload(obj, 'func_15048C30')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 34)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)
        self.assertEqual(self.words[0], 0xE7AC0000)

    def test_constants_and_callers(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for address, offset, size in [(0x80085FD0, 0x22AA90, 28), (0x80099020, 0x23DAE0, 80)]:
                start = elf_slot_offset(self.image, address, size)
                rom.seek(offset)
                self.assertEqual(self.image[start:start + size], rom.read(size))
        for address, delay in [(0x15122240, 0x46123303), (0x15049010, 0x46104303)]:
            start = elf_slot_offset(self.image, address, 8)
            self.assertEqual(struct.unpack_from('>2I', self.image, start), (0x0D41230C, delay))

    def test_no_word_patches(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_15048C30' for row in csv.DictReader(ledger)))
