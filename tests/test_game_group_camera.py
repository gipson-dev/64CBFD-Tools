"""Verify the group camera bounds and constant pool."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class GroupCameraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x14EE80)
            cls.words = struct.unpack('>140I', rom.read(560))

    def test_group_words(self):
        start = elf_slot_offset(self.image, 0x151219D0, 560)
        self.assertEqual(struct.unpack_from('>140I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_14EE80.c.o'
        data, refs = payload(obj, 'func_151219D0')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 10)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)
        self.assertEqual(self.words[0], 0x27BDFFE8)
        self.assertEqual(self.words[-3:], (0xD7B60010, 0x03E00008, 0x27BD0018))


        self.assertEqual(refs[8], [('R_MIPS_HI16', 'D_800A3420')])
        self.assertEqual(refs[12], [('R_MIPS_LO16', 'D_800A3420')])
        self.assertEqual(refs[16], refs[8])
        self.assertEqual(refs[36], refs[12])
        self.assertEqual(struct.unpack_from('>H', data, 38)[0], 4)

    def test_constants_and_caller(self):
        pool = elf_slot_offset(self.image, 0x800A3420, 16)
        self.assertEqual(self.image[pool:pool + 16], struct.pack('>ffII', 10000, -10000, 0, 0))
        caller = elf_slot_offset(self.image, 0x15128600, 8)
        self.assertEqual(struct.unpack_from('>2I', self.image, caller), (0x0D448674, 0x02002025))
        self.assertFalse(any(w >> 26 == 3 for w in self.words))

    def test_no_word_patches(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_151219D0' for row in csv.DictReader(ledger)))
