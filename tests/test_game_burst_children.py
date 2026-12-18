"""Check burst allocation, random draws and child payload copy."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class BurstChildrenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1A5440.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15177F90')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot_and_callers(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1A5440)
            self.assertEqual(self.linked(0x15177F90, 728), rom.read(728))
        for site, delay in ((0x1509DDA4, 0xAFA90024), (0x1518339C, 0xAFA80014),
                            (0x151833EC, 0xAFAD0014)):
            self.assertEqual(struct.unpack('>2I', self.linked(site, 8)), (0x0D45DFE4, delay))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15177F90' in row for row in csv.reader(ledger)))

    def test_allocator_random_and_copy_sequence(self):
        self.assertEqual(len(self.raw), 728)
        self.assertEqual(len(self.refs), 11)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15167A68', 'func_150ADA20', 'func_15048A40',
                                 'func_150489B0', 'func_150ADA20', 'func_150ADA20',
                                 'func_150ADA20', 'func_15167A68', 'bcopy'])

    def test_payload_stack_write_coverage(self):
        # The 56-byte copy deliberately includes ranges untouched by this routine.
        touched = set()
        for word in struct.unpack('>182I', self.raw):
            width = {40: 1, 41: 2, 43: 4}.get(word >> 26)
            offset = (word & 0xFFFF) - 0xB8
            if width and (word >> 21) & 31 == 29 and 0 <= offset < 56:
                touched.update(range(offset, offset + width))
        self.assertEqual(set(range(56)) - touched, {8, 9, 10, 11, 28, 29, 30, 48, 49, 50, 51, 54, 55})
        self.assertEqual(struct.unpack_from('>I', self.raw, 160 * 4)[0], 0x24060038)
