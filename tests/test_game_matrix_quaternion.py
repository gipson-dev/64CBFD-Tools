"""Verify the matrix-to-quaternion conversion and its retail call sites."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class MatrixQuaternionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x77168)
            cls.words = struct.unpack('>137I', rom.read(548))

    def test_quaternion_words(self):
        start = elf_slot_offset(self.image, 0x15049CB8, 548)
        self.assertEqual(struct.unpack_from('>137I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_770F0.c.o'
        data, refs = payload(obj, 'func_15049CB8')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 6)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)

    def test_quaternion_inputs(self):
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        table = elf_slot_offset(self.image, symbols['D_80085FF0'], 12)
        threshold = elf_slot_offset(self.image, symbols['D_80099090'], 4)
        self.assertEqual(struct.unpack_from('>3I', self.image, table), (1, 2, 0))
        self.assertEqual(struct.unpack_from('>I', self.image, threshold)[0], 0x3C23D70A)
        self.assertEqual([i for i, w in enumerate(self.words) if w >> 26 == 3], [21, 95])
        for i in (21, 95):
            self.assertEqual(self.words[i], 0x0C00994C)

    def test_retail_caller(self):
        # The live caller is still a placeholder. Pin the retail argument setup.
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x66C58)
            self.assertEqual(struct.unpack('>10I', rom.read(40)), (
                0x27A40130, 0x27A500B8, 0x0D41272E, 0xAFAB0068, 0x27A40170,
                0x0D41272E, 0x27A500A8, 0x27A400B8, 0x0D412710, 0x27A500A8))

    def test_schedule_and_spill_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15049CB8']
        self.assertEqual([int(r['offset'], 0) // 4 for r in rows], [19, 43, 44, 92, 95, 98, 105])
        self.assertEqual([r['insert_after'] for r in rows if r['insert_after']], ['0x8FBF001C'])
        self.assertTrue(all(r['omit'] == 'false' for r in rows))
