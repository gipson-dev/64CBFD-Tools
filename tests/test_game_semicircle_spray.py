"""Check callback semicircle spray, loop scheduling and constant references."""
from collections import Counter
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SemicircleSprayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1BA1D0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1518CD20')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_retail_call_sites_and_installed_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for site, delay in ((0x150BFE34, 0xAFAA004C), (0x150BFEF4, 0x00003025)):
                rom.seek(site - 0x15000000 + 0x2D4B0)
                self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0D463348, delay))
            rom.seek(0x1BA1D0)
            self.assertEqual(self.linked(0x1518CD20, 296 * 4), rom.read(296 * 4))

    def test_spray_constants_and_calls(self):
        self.assertEqual(self.linked(0x800A7450, 16),
                         struct.pack('>4f', 3.1415927, 1.040569, 0.853381, 0.001))
        self.assertEqual(len(self.raw), 296 * 4)
        self.assertEqual(len(self.refs), 23)
        calls = Counter(symbol for refs in self.refs.values()
                        for kind, symbol in refs if kind == 'R_MIPS_26')
        self.assertEqual(calls, {
            'func_150ADA20': 5, 'func_150ADA68': 4, 'func_10003C6C': 2,
            'func_1514373C': 1, 'func_15145DB4': 1, 'func_15130280': 1, 'memcpy': 1,
        })
        for index, (hi, lo) in enumerate(((64, 65), (106, 107), (108, 109), (149, 166))):
            self.assertEqual(self.refs[4 * hi], [('R_MIPS_HI16', 'D_800A7450')])
            self.assertEqual(self.refs[4 * lo], [('R_MIPS_LO16', 'D_800A7450')])
            self.assertEqual(struct.unpack_from('>H', self.raw, 4 * lo + 2)[0], 4 * index)

    def test_taken_delay_slot_and_exit_offsets(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1518CD20']
        self.assertEqual(len(rows), 17)
        words = struct.unpack('>296I', self.raw)
        changes = {}
        for row in rows:
            index = int(row['offset'], 0) // 4
            self.assertEqual(words[index], int(row['replacement'], 0))
            self.assertEqual(row['filename'], 'generated_1BA1D0')
            self.assertEqual(row['omit'], 'false')
            if row['insert_after']:
                self.assertEqual(index, 276)
                self.assertEqual(int(row['insert_after'], 0), words[175])
            if row['expected_relocations'] == '-':
                changes[index] = int(row['expected'], 0)
            else:
                self.assertEqual(row['expected_relocations'].split(':')[1], '.rodata')
                self.assertEqual(row['replacement_relocations'].split(':')[1], 'D_800A7450')
        self.assertEqual(sorted(changes), [33, 54, 56, 271, 272, 273, 274, 275, 276])
        for index in (33, 54, 56):
            self.assertEqual(words[index], changes[index] + 1)
        self.assertEqual(words[271:276], tuple(changes[i] for i in (272, 271, 274, 273, 276)))
        self.assertEqual(changes[275], 0x1E80FF9B)
        self.assertEqual(words[276:278], (0x5E80FF9B, words[175]))
        self.assertEqual(words[175], 0x8FA30104)
