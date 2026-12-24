"""Check the 80-byte effect payload and split literal pool."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class EffectPayloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_176A00.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1514B8E4')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_effect_constructor(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x178D94)
            self.assertEqual(self.linked(0x1514B8E4, 804), rom.read(804))
        calls = [(at, sym) for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        self.assertEqual(calls, [(640, 'func_150ADA20'), (744, 'func_1513D2F0'),
                                 (772, 'memcpy')])

    def test_literal_bindings_only(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.reader(ledger) if 'func_1514B8E4' in r]
        self.assertEqual(rows, [])
        loads = [at for at, refs in self.refs.items()
                 if refs == [('R_MIPS_LO16', 'D_800A5860')]]
        self.assertEqual(sorted(struct.unpack_from('>H', self.raw, at+2)[0] for at in loads),
                         list(range(0, 40, 4)))
        self.assertEqual(sum(refs == [('R_MIPS_HI16', 'D_800A5860')]
                             for refs in self.refs.values()), 10)
        self.assertEqual(self.linked(0x800A5860, 40),
                         (self.root / 'conker.us.bin').read_bytes()[0x24A320:0x24A348])

    def test_callers_and_payload_size(self):
        for site, delay in [(0x1518FACC, 0xAFAC0044), (0x151A9804, 0xAFB90044)]:
            with (self.root / 'conker.us.bin').open('rb') as rom:
                rom.seek(site - 0x15000000 + 0x2D4B0)
                pair = rom.read(8)
            self.assertEqual(pair, struct.pack('>2I', 0x0D452E39, delay))
        self.assertEqual(self.linked(0x151A9804, 8), pair)
        self.assertEqual(self.linked(0x1514BBE4, 4), struct.pack('>I', 0x24060050))
