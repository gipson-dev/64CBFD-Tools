"""Check the particle ring callback and its register allocation."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


def compare_fprs(raw, final):
    """Track equivalent FPR values through branches and delay slots."""
    if len(raw) != len(final):
        raise AssertionError('length')
    pending = [(0, None, frozenset((i, i) for i in range(32)))]
    visited = {}
    while pending:
        pc, delay, pairs = pending.pop()
        key = (pc, delay)
        if key in visited:
            common = visited[key] & pairs
            if common == visited[key]:
                continue
            pairs = common
        visited[key] = pairs
        x, y = raw[pc], final[pc]
        op, fmt, fn = x >> 26, (x >> 21) & 31, x & 63
        reads, writes = [], []
        if op in (49, 53):
            writes = [16]
        elif op in (57, 61):
            reads = [16]
        elif op == 17:
            if fmt == 4:
                writes = [11]
            elif fmt == 0:
                reads = [11]
            elif fmt in (16, 20):
                reads = [11] if fn in (32, 36) else [11, 16]
                if fn < 48:
                    writes = [6]
            elif fmt not in (2, 6, 8):
                raise AssertionError(pc)
        mask = sum(31 << field for field in reads + writes)
        if (x ^ y) & ~mask:
            raise AssertionError(('non-register difference', pc))
        for field in reads:
            if ((x >> field) & 31, (y >> field) & 31) not in pairs:
                raise AssertionError(('different input', pc))
        for field in writes:
            a, b = (x >> field) & 31, (y >> field) & 31
            pairs = frozenset((i, j) for i, j in pairs if i != a and j != b) | {(a, b)}
        if delay is not None:
            if delay == 'return':
                continue
            if delay == 'call':
                pairs = frozenset((i, j) for i, j in pairs if i >= 20 and j >= 20) | {(0, 0)}
                delay = pc + 1
            pending.append((delay, None, pairs))
        elif op == 3:
            pending.append((pc + 1, 'call', pairs))
        elif op == 0 and fn == 8:
            pending.append((pc + 1, 'return', pairs))
        elif op == 0 and fn == 13:
            continue
        elif op in (1, 4, 5, 20, 21) or (op == 17 and fmt == 8):
            target = pc + 1 + ((x & 65535) ^ 32768) - 32768
            pending.append((pc + 1, target, pairs))
            likely = op in (20, 21) or (op == 17 and x & 0x20000)
            if likely:
                pending.append((pc + 2, None, pairs))
            elif op != 4 or ((x >> 21) & 31) != ((x >> 16) & 31):
                pending.append((pc + 1, pc + 2, pairs))
        else:
            pending.append((pc + 1, None, pairs))
    return {pc for pc, delay in visited}


class ParticleRingEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_E1280.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150B4294')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_dispatcher(self):
        self.assertEqual(len(self.raw), 1148)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0xE1744)
            self.assertEqual(self.linked(0x150B4294, 1148), rom.read(1148))
            rom.seek(0x22ED18)
            self.assertEqual(self.linked(0x8008A258, 4), rom.read(4))
        self.assertEqual(self.linked(0x8008A23C + 7 * 4, 4), struct.pack('>I', 0x150B4294))
        self.assertEqual(self.linked(0x15147820, 8), struct.pack('>II', 0x0320F809, 0))

    def test_register_equivalence(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.reader(f) if r[1] == 'func_150B4294']
        self.assertEqual(len(rows), 61)
        final = list(struct.unpack('>287I', self.raw))
        raw = final.copy()
        changed = set()
        for row in rows:
            off = int(row[2], 16)
            self.assertNotIn(off, self.refs)
            self.assertEqual(row[5:7], ['-', '-'])
            self.assertEqual(final[off // 4], int(row[4], 16))
            raw[off // 4] = int(row[3], 16)
            self.assertNotEqual(raw[off // 4], final[off // 4])
            changed.add(off // 4)
        self.assertEqual(len(changed), 61)
        self.assertTrue(changed <= compare_fprs(raw, final))
        raw[47] ^= 1 << 11
        with self.assertRaises(AssertionError):
            compare_fprs(raw, final)

    def test_random_and_burst_calls(self):
        self.assertEqual(len(self.refs), 8)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_' + x for x in (
            '150ADA20', '151423D8', '150B5088', '150ADA68')])
