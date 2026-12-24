"""Check the impact emitters, the direct caller and the shared float binding."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class ImpactEmitterTests(unittest.TestCase):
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

    def test_impact_words(self):
        expected = self.retail(0x1E8ACC, 1152)
        self.assertEqual(self.linked(0x151BB61C, 1152), expected)
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BB61C')
        self.assertEqual(len(refs), 38)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>288I', expected))
        self.assertEqual(refs[760], [('R_MIPS_HI16', 'D_800AA7F4')])
        self.assertEqual(refs[764], [('R_MIPS_LO16', 'D_800AA7F4')])
        self.assertEqual(refs[276], [('R_MIPS_26', 'func_150AC9C0')])

    def test_impact_caller(self):
        self.assertEqual(self.linked(0x1506A724, 60), self.retail(0x97BD4, 60))
        self.assertEqual(self.linked(0x1506A748, 4), bytes.fromhex('0D46ED87'))
        self.assertEqual(self.linked(0x800AA718, 72), self.retail(0x24F1D8, 72))
        self.assertEqual(self.linked(0x800AA7E0, 44), self.retail(0x24F2A0, 44))

    def test_impact_scale(self):
        # Rounding this literal to 0.02 changes its last bit.
        self.assertEqual(self.linked(0x800AA7F4, 4), struct.pack('>f', 0.0200000014))
        self.assertNotEqual(self.linked(0x800AA7F4, 4), struct.pack('>f', 0.02))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_151BB61C']
        self.assertEqual(rows, [])
        # The adjacent quad updater now owns the first literal of its own pool.
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BE210')
        self.assertEqual(refs[436], [('R_MIPS_HI16', 'D_800AA8A4')])
        self.assertEqual(refs[440], [('R_MIPS_LO16', 'D_800AA8A4')])
        self.assertEqual(struct.unpack_from('>H', data, 442)[0], 0)
        self.assertEqual(self.linked(0x151BE210, 680), self.retail(0x1EB6C0, 680))
