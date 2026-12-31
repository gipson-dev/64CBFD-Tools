"""Check four-segment matrix chain and the compiler schedule."""
import csv
from pathlib import Path
import struct
import unittest

from tools.tests.test_game_paired_schedules import PairedScheduleMixin
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


def scheduled(words):
    """Reorder address calculations only. Keep each load, store and FP op in order."""
    if len(words) != 225:
        raise ValueError("unexpected matrix routine length")
    out = list(words)

    def rename(index, mapping):
        word = words[index]
        opcode = word >> 26
        assert opcode in (0, 4, 5, 9, 15, 35, 40, 49)
        shifts = (21, 16, 11) if opcode == 0 else (21,) if opcode == 49 else (21, 16)
        for shift in shifts:
            old = word >> shift & 31
            out[index] ^= (old ^ mapping.get(old, old)) << shift

    for i in range(24, 36):
        rename(i, {14: 11, 15: 12})
    for i in (51, 52, 54, 57, 78, 88, 94):
        rename(i, {6: 3, 10: 14, 25: 13})
    for i in range(202, 207):
        rename(i, {11: 15, 13: 25, 12: 24})

    # Both schedules compute the sample address in the branch delay slot.
    rename(97, {9: 4, 10: 14})
    for i in (141, 142, 148, 151, 156, 159):
        rename(i, {9: 4})

    # Retail reuses v0 for each row after its last load. Only the three
    # later address calculations move, preserving all memory operations.
    rows = [98, 100, 107, 108]
    for i in rows:
        rename(i, {6: 3, 3: 2, 4: 2, 5: 2})
    for i in range(99, 119):
        if words[i] >> 26 == 49:
            rename(i, {3: 2, 4: 2, 5: 2})
    order = [i for i in range(98, 119) if i not in rows]
    for dest, src in zip((98, 104, 111, 118), rows):
        order.insert(dest - 98, src)
    assert sorted(order) == list(range(98, 119))
    out[98:119] = [out[i] for i in order]
    return out


class ChainMatricesTests(PairedScheduleMixin, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_68C70.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1503CB98')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_complete_aligned_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x6A048)
            self.assertEqual(self.linked(0x1503CB98, 904), rom.read(904))
        self.assertEqual(self.linked(0x1503CF1C, 4), bytes(4))

    def test_matrix_helper_order(self):
        self.assertEqual(len(self.raw), 900)
        self.assertEqual(len(self.refs), 5)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150A9B0C', 'func_150440A0', 'func_15043EC8'])

    def test_address_schedule_and_register_changes(self):
        # Undo the checked substitutions, then derive the entire padded body
        # from the compiler words without consulting the ROM.
        padded = list(struct.unpack('>225I', self.raw))
        compiler = padded.copy()
        offsets = set()
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            for row in csv.reader(ledger):
                if 'func_1503CB98' not in row:
                    continue
                offset, expected, replacement = (int(x, 16) for x in row[2:5])
                self.assertEqual(offset % 4, 0)
                self.assertNotIn(offset, offsets)
                offsets.add(offset)
                self.assertEqual(row[5], row[6])
                self.assertEqual(row[8:], ['', '', 'false'])
                self.assertNotEqual(expected, replacement)
                self.assertEqual(padded[offset // 4], replacement)
                compiler[offset // 4] = expected
        self.assertEqual(len(offsets), 51)
        self.assertEqual(scheduled(compiler), padded)

    def test_chain_profile(self):
        default, selected = self.compare_profiles(
            "src/game/generated_68C70.c", "func_1503CB98", "-Wo,-nordstore", 900, (5, 5, 5))
        self.assertEqual(len(default), 68)
        self.assertEqual(len(selected), 51)
