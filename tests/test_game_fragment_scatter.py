"""Check callback fragment scatter, retail call sites and constant references."""
from collections import Counter
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class FragmentScatterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1B8B60.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1518B6B0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_retail_call_sites_and_installed_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for site, delay in ((0x150299B8, 0x93A70773), (0x150BFB98, 0xAFAA004C)):
                rom.seek(site - 0x15000000 + 0x2D4B0)
                self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0D462DAC, delay))
            rom.seek(0x1B8B60)
            self.assertEqual(self.linked(0x1518B6B0, 248 * 4), rom.read(248 * 4))
        self.assertEqual(self.linked(0x1518BA88, 8), bytes(8))

    def test_scatter_constants_and_calls(self):
        self.assertEqual(self.linked(0x800A7400, 16), struct.pack('>4f', 0.4, -1.3, 0.7, 0.3))
        self.assertEqual(len(self.raw), 246 * 4)
        self.assertEqual(len(self.refs), 31)
        calls = Counter(symbol for refs in self.refs.values()
                        for kind, symbol in refs if kind == 'R_MIPS_26')
        self.assertEqual(calls, {
            'func_150ADA20': 7, 'func_150ADA68': 8, 'func_151423D8': 4,
            'func_15132A4C': 1, 'func_151429E0': 2, 'func_1518CA80': 1,
        })
        for index, (hi, lo) in enumerate(((22, 23), (24, 26), (66, 67), (68, 69))):
            self.assertEqual(self.refs[4 * hi], [('R_MIPS_HI16', 'D_800A7400')])
            self.assertEqual(self.refs[4 * lo], [('R_MIPS_LO16', 'D_800A7400')])
            self.assertEqual(struct.unpack_from('>H', self.raw, 4 * lo + 2)[0], 4 * index)

    def test_no_instruction_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(r['function'] == 'func_1518B6B0' for r in csv.DictReader(ledger)))
