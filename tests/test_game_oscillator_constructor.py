"""Check the oscillator constructor and segment attachment."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class OscillatorConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1E6260.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151B8DB0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_attachment_inputs(self):
        self.assertEqual(len(self.raw), 1124)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1E6260)
            self.assertEqual(self.linked(0x151B8DB0, 1124), rom.read(1124))
            rom.seek(0x24EFA0)
            self.assertEqual(self.linked(0x800AA4E0, 132), rom.read(132))
        self.assertEqual(self.linked(0x80095B70, 4), bytes(range(2, 6)))

    def test_scheduling_and_payload_pointer(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.reader(f) if r[1] == 'func_151B8DB0']
        self.assertEqual([int(row[2], 16) // 4 for row in rows],
                         [125, 126, 150, 151, 152, 219, 221])
        # Word 220 stores scale[1] without a patch between the two guarded words.
        self.assertNotIn(0x370, self.refs)
        self.assertEqual(struct.unpack_from('>I', self.raw, 0x370), (0xE7AE0064,))
        for row in rows:
            off = int(row[2], 16)
            self.assertNotIn(off, self.refs)
            self.assertEqual(struct.unpack_from('>I', self.raw, off)[0], int(row[4], 16))
        # The copy destination survives memcpy at sp+0x40. Its child is at +4.
        self.assertEqual(struct.unpack_from('>I', self.raw, 0x254), (0xAFA40040,))
        self.assertEqual(struct.unpack_from('>II', self.raw, 0x448), (0x8FAE0040, 0xADC20004))

    def test_effect_pool_relocations(self):
        pool = [(kind, struct.unpack_from('>H', self.raw, off + 2)[0])
                for off, refs in sorted(self.refs.items())
                for kind, symbol in refs if symbol == 'D_800AA540']
        expected = []
        for offset in range(0, 36, 4):
            expected.extend([('R_MIPS_HI16', 0), ('R_MIPS_LO16', offset)])
        self.assertEqual(pool, expected)

    def test_callers_and_effect_sequence(self):
        for site in (0x1500982C, 0x15009858, 0x1500A2DC):
            delay = 0x9125FFCD if site == 0x1500A2DC else 0x24070001
            self.assertEqual(self.linked(site, 8), struct.pack('>II', 0x0D46E36C, delay))
        self.assertEqual(len(self.refs), 30)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, [
            'func_150ADA68', 'func_1510F800', 'func_1510FD20', 'func_15132A4C',
            'memcpy', 'func_1516037C', 'memcpy', 'func_151407D0'])
