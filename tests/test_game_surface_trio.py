"""Check the surface effect trio, retail dispatch and per-layer initialization."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SurfaceTrioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1F4650.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151C9198')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1F6648)
            self.assertEqual(self.linked(0x151C9198, 828), rom.read(828))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(len(row) > 1 and row[1] == 'func_151C9198'
                                 for row in csv.reader(ledger)))

    def test_retail_caller_and_size_constant(self):
        # The caller is still a stub in the linked image.
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for offset, delay in [(0x1F4DC8, 0xAFAE001C), (0x1F4E00, 0xAFAC001C)]:
                rom.seek(offset)
                self.assertEqual(rom.read(8), struct.pack('>2I', 0x0D472466, delay))
        self.assertEqual(self.linked(0x800AAC7C, 4), struct.pack('>f', 0.4))

    def test_surface_helpers(self):
        self.assertEqual(len(self.refs), 12)
        calls = [(at, sym) for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        self.assertEqual(calls, [(48, 'func_15144E80'), (68, 'func_15145974'),
                                 (396, 'func_15132A4C'), (428, 'func_15133760'),
                                 (580, 'func_15132A4C'), (612, 'func_15133760'),
                                 (644, 'memcpy'), (732, 'func_15132A4C'),
                                 (764, 'func_15133760'), (796, 'memcpy')])
