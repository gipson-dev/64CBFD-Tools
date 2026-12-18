"""Check UV rotation, caller bindings and the extra retail return."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class TextureCoordinateRotationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_C1D70.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15094AB8')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_rotation_and_neighbor_slots(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0xC1E4C)
            self.assertEqual(self.linked(0x1509499C, 0x504), rom.read(0x504))
            rom.seek(0x242960)
            self.assertEqual(self.linked(0x8009DEA0, 4), rom.read(4))

    def test_rotation_calls(self):
        for pc in (0x15062F7C, 0x1511DBA8):
            self.assertEqual(self.linked(pc, 4), struct.pack('>I', 0x0D4252AE))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x14A7C4)
            self.assertEqual(rom.read(4), struct.pack('>I', 0x0D4252AE))
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['sinf', 'cosf'])

    def test_second_return_after_body(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            patches = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15094AB8']
        self.assertEqual(len(patches), 1)
        row = patches[0]
        self.assertEqual([int(row[key], 0) for key in ('offset', 'expected', 'replacement', 'insert_after')],
                         [0x3DC, 0, 0, 0x03E00008])
        self.assertEqual(len(self.raw), 249 * 4)
        self.assertEqual(self.linked(0x15094E90, 16), struct.pack('>4I', 0x03E00008, 0, 0x03E00008, 0))
