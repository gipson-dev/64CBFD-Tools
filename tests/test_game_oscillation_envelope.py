"""Verify the camera oscillation envelope and its retail call sequence."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class OscillationEnvelopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x15AE30)
            cls.words = struct.unpack('>244I', rom.read(976))

    def test_envelope_words(self):
        start = elf_slot_offset(self.image, 0x1512D980, 976)
        self.assertEqual(struct.unpack_from('>244I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_15ABA0.c.o'
        data, refs = payload(obj, 'func_1512D980')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 32)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words[:-2])

    def test_frame_and_samples(self):
        self.assertEqual(self.words[0], 0x27BDFFD8)
        self.assertEqual(self.words[-5:], (0x27BD0028, 0x03E00008, 0, 0, 0))
        calls = [(i, 0x10000000 | ((w & 0x03FFFFFF) << 2))
                 for i, w in enumerate(self.words) if w >> 26 == 3]
        self.assertEqual(calls, [
            (13, 0x150ADA20), (54, 0x15047D60), (75, 0x15047D60),
            (97, 0x15047D60), (119, 0x15047D60), (221, 0x1512D6F0)])

    def test_retail_call_and_constants(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            # The caller still differs in the production ELF.
            rom.seek(0x15047C)
            self.assertEqual(struct.unpack('>2I', rom.read(8)), (0x0D44B660, 0x02002025))
            rom.seek(0x2481B0)
            start = elf_slot_offset(self.image, 0x800A36F0, 32)
            self.assertEqual(self.image[start:start + 32], rom.read(32))

    def test_float_register_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512D980']
        self.assertEqual([int(r['offset'], 0) // 4 for r in rows],
                         [41, 42, 44, 47, 49, 53, 57, 60, 61, 67, 92, 100, 101, 104, 105, 111])
        for row in rows:
            self.assertEqual(row['expected_relocations'], row['replacement_relocations'])
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['omit'], 'false')
            before, after = (int(row[key], 0) for key in ('expected', 'replacement'))
            mask = 0x001F0000 if before >> 26 == 49 else 0xF800 if before >> 21 == 0x224 else 0x001FFFC0
            self.assertEqual(before & ~mask, after & ~mask)
