"""Verify the trail sampler at its linked entry, caller and relocation sites."""
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class TrailSamplerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.symbols = {name: row[1] for _, name, row, _ in symbol_rows(cls.image) if name}

    def linked(self, address, length):
        start = elf_slot_offset(self.image, address, length)
        return self.image[start:start + length]

    def compare_rom(self, address, offset, size):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(offset)
            expected = rom.read(size)
        self.assertEqual(len(expected), size)
        self.assertEqual(self.linked(address, size), expected)
        return expected

    def test_sampler_and_distance(self):
        self.compare_rom(0x151BC794, 0x1E9C44, 191 * 4)
        self.compare_rom(0x15143E64, 0x171314, 12 * 4)
        self.compare_rom(0x800AA848, 0x24F308, 8)

    def test_second_callback(self):
        self.assertEqual(self.symbols['D_8008A23C'] + 10 * 4, 0x8008A264)
        table = self.compare_rom(0x8008A23C, 0x22ECFC, 18 * 4)
        self.assertEqual(struct.unpack_from('>I', table, 40)[0], 0x151BC794)
        caller = self.compare_rom(0x15147740, 0x174BF0, 400)
        self.assertEqual(struct.unpack_from('>I', caller, 0xE0)[0], 0x0320F809)

    def test_phase_coefficient_relocation(self):
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BC794')
        # Moving the stack address setup earlier shifts the low half by one word.
        self.assertNotIn(63 * 4, refs)
        self.assertEqual(refs[64 * 4], [('R_MIPS_LO16', 'D_800AA84C')])
        self.assertEqual(refs[58 * 4], [('R_MIPS_HI16', 'D_800AA84C')])
        linked = self.linked(0x151BC794, 191 * 4)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>191I', linked))
