"""Verify the camera view update and its projection arguments."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraViewUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x15010C)
            cls.retail = rom.read(1044)

    def test_full_view_slot(self):
        start = elf_slot_offset(self.image, 0x15122C5C, 1044)
        self.assertEqual(self.image[start:start + 1044], self.retail)

    def test_view_caller_and_projection_arguments(self):
        caller = elf_slot_offset(self.image, 0x15122BD4, 8)
        self.assertEqual(struct.unpack_from('>2I', self.image, caller), (0x0D448B17, 0x02002025))
        call = elf_slot_offset(self.image, 0x15122E68, 12)
        self.assertEqual(struct.unpack_from('>3I', self.image, call),
                         (0xE7A00010, 0x0D442C4A, 0x00402025))
        blend = elf_slot_offset(self.image, 0x800A34D4, 4)
        self.assertEqual(struct.unpack_from('>f', self.image, blend), struct.unpack('>f', struct.pack('>f', 0.1)))

    def test_view_relocations(self):
        obj = self.root / 'build/src/game_14FF90.c.o'
        raw, refs = payload(obj, 'func_15122C5C')
        self.assertEqual(len(refs), 53)
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(self.image) if name}
        self.assertEqual(tuple(bound_blob(raw, refs, symbols)), struct.unpack('>261I', self.retail))
        self.assertEqual(sum(kind == 'R_MIPS_26' for items in refs.values() for kind, _ in items), 41)

    def test_view_has_no_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_15122C5C' for row in csv.DictReader(ledger)))
