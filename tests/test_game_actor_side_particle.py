"""Check actor particle dispatch, constant bindings and random calls."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ActorSideParticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_E8C10.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150BCBBC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_full_slot_and_constants(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0xEA06C)
            self.assertEqual(self.linked(0x150BCBBC, 1020), rom.read(1020))
            rom.seek(0x2449A4)
            self.assertEqual(self.linked(0x8009FEE4, 20), rom.read(20))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.reader(ledger) if len(r) > 1 and r[1] == 'func_150BCBBC']
        self.assertEqual(rows, [])
        loads = [i for i, entries in self.refs.items()
                 if entries == [('R_MIPS_LO16', 'D_8009FEE4')]]
        self.assertEqual(sorted(struct.unpack_from('>H', self.raw, i+2)[0] for i in loads),
                         list(range(0, 20, 4)))
        self.assertEqual(sum(entries == [('R_MIPS_HI16', 'D_8009FEE4')]
                             for entries in self.refs.values()), 5)

    def test_actor_wrapper(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x6F004 + 0x2D4B0)
            self.assertEqual(self.linked(0x1506F004, 40), rom.read(40))
        self.assertEqual(self.linked(0x1506F014, 8), struct.pack('>2I', 0x0D42F2EF, 0x8C84154C))

    def test_side_particle_calls(self):
        self.assertEqual(len(self.refs), 31)
        calls = [sym for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        integer, fraction, sine = 'func_150ADA20', 'func_150ADA68', 'func_151423D8'
        self.assertEqual(calls, [integer, integer, sine, sine] + [fraction] * 3
                         + [integer] * 3 + [sine, sine] + [fraction] * 8 + ['func_15132A4C'])
