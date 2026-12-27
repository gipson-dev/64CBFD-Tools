"""Check attachment scatter dispatch, register guards and child height."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class AttachmentScatterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_EEE70.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150C1A40')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_register_guards(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0xEEEF0)
            self.assertEqual(self.linked(0x150C1A40, 1012), rom.read(1012))
            rom.seek(0x244CD0)
            self.assertEqual(self.linked(0x800A0210, 20), rom.read(20))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.reader(ledger) if len(r) > 1 and r[1] == 'func_150C1A40']
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(r[5].endswith(':.rodata') for r in rows), 0)
        self.assertEqual([int(r[2], 16) for r in rows if r[5] == '-'], [660, 668, 692, 696])

    def test_effect_pool_relocations(self):
        pool = [(kind, struct.unpack_from('>H', self.raw, off + 2)[0])
                for off, refs in sorted(self.refs.items())
                for kind, symbol in refs if symbol == 'D_800A0210']
        expected = []
        for offset in range(0, 20, 4):
            expected.extend([('R_MIPS_HI16', 0), ('R_MIPS_LO16', offset)])
        self.assertEqual(pool, expected)

    def test_dispatch_entry(self):
        self.assertEqual(self.linked(0x8008A0B4 + 7 * 8, 8), struct.pack('>Ii', 0x150C1A40, -1))
        self.assertEqual(self.linked(0x15141B58, 8), struct.pack('>2I', 0x0320F809, 0x00003025))

    def test_scatter_calls_and_child_height(self):
        self.assertEqual(len(self.refs), 26)
        calls = [sym for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        integer, fraction, sine = 'func_150ADA20', 'func_150ADA68', 'func_151423D8'
        self.assertEqual(calls, ['func_150C19C0', 'func_1514C2F0', 'func_15165F80',
                                 integer, integer, fraction, sine, sine, integer]
                         + [fraction] * 6 + ['func_15132A4C'])
        self.assertEqual(self.linked(0x150C1A40 + 940, 8), struct.pack('>2I', 0xC6480180, 0xE4480170))
