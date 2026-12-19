"""Verify the quad axes before and after the retail instruction schedule."""
import csv
import math
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ENTRY = 0x1513D6FC
OUTPUT = 0x80020000
COSINE = 0x151423D8
SLOPES = 0x1510E388
EDGES = 0x15144E80
NORMALIZE = 0x15145128


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


def floating(word):
    return struct.unpack('>f', struct.pack('>I', word))[0]


class BasisOracle(TriangleOracle):
    def execute(self, word):
        op = word & 63
        if word >> 21 != 0x230 or op not in (3, 4, 5, 6, 7):
            return super().execute(word)
        value = self.f[word >> 11 & 31]
        if op == 3:
            value = bits(floating(value) / floating(self.f[word >> 16 & 31]))
        elif op == 4:
            value = bits(math.sqrt(floating(value)))
        elif op == 5:
            value &= 0x7fffffff
        elif op == 7:
            value ^= 0x80000000
        self.f[word >> 6 & 31] = value

    def record_call(self, target):
        self.calls.append((target, tuple(self.arguments(1 if target == COSINE else 4))))

    def hook(self, target):
        args = self.calls[-1][1]
        result, cosine = 1, 0
        if target == COSINE:
            angle = args[0]
            assert 0 <= angle <= 255
            index = angle & 63
            cosine = self.table[64 - index if angle & 64 else index]
            if 64 <= angle < 192:
                cosine ^= 0x80000000
        elif target == SLOPES:
            assert args[:2] == (0x80030000, 0x80040000)
            self.put(args[2], bits(self.sx), 4)
            self.put(args[3], bits(self.sz), 4)
            result = int(self.failure != 1)
        elif target == EDGES:
            assert args[0] == 0x80040000
            for dest, values in zip(args[1:], ((3, 4, 0), (0, -4, 3), (1, 2, 3))):
                for i, value in enumerate(values):
                    self.put(dest + 4*i, bits(value), 4)
            result = int(self.failure != 1)
        else:
            assert target == NORMALIZE and args[0] == args[1]
            # Both fixture edges have length five.
            for i in range(3):
                p = args[0] + 4*i
                self.put(p, bits(floating(self.get(p, 4)) / 5), 4)
            self.put(args[2], bits(5), 4)
            self.put(args[3], bits(0.2), 4)
            result = int(self.failure != len(self.calls) - 2)
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.r[2] = result
        self.f[:20] = [0x7fc00000] * 20
        self.f[0] = cosine


def simulate(words, table, angle, mode, dimensions, failure, slopes):
    width, height = dimensions
    args = (OUTPUT, angle & 0xffffffff, bits(width), bits(height), 0x80030000, 0x80040000, mode)
    memory = dict.fromkeys(range(OUTPUT, OUTPUT + 24), 0xa5)
    cpu = BasisOracle(words, memory, phase=8*(angle % 2), entry=ENTRY, arguments=args)
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    for i, value in enumerate(args[4:]):
        cpu.put(cpu.r[29] + 16 + 4*i, value, 4)
    cpu.table, cpu.failure = table, failure
    cpu.sx, cpu.sz = slopes
    cpu.run()
    cpu.result = (cpu.r[2], *(cpu.get(OUTPUT + 4*i, 4) for i in range(6)))
    assert cpu.calls[0] == (COSINE, ((angle-64) & 255,))
    assert cpu.calls[1] == (COSINE, (angle & 255,))
    assert cpu.r[2] == int(failure != 1 if mode else failure == 0)
    if not cpu.r[2]:
        assert cpu.result[1:] == (0xa5a5a5a5,) * 6
    return cpu


class QuadBasisTests(unittest.TestCase):
    def reverse_schedule(self, installed, ledger):
        rows = {}
        with ledger.open(newline='') as stream:
            for row in csv.DictReader(stream):
                if row['function'] != 'func_1513D6FC':
                    continue
                self.assertEqual(row['filename'], 'game_169510')
                self.assertEqual(row['omit'], 'false')
                offset = int(row['offset'], 0)
                self.assertIn(offset, range(0, 254*4, 4))
                self.assertNotIn(offset // 4, rows)
                rows[offset // 4] = row
        self.assertEqual(len(rows), 184)
        original = []
        cursor = 0
        for index in range(254):
            word = installed[cursor]
            cursor += 1
            if index in rows:
                row = rows[index]
                self.assertEqual(row['expected_relocations'], '-')
                self.assertEqual(row['replacement_relocations'], '-')
                self.assertEqual(word, int(row['replacement'], 0))
                word = int(row['expected'], 0)
                if row['insert_after']:
                    self.assertIn(index, (246, 247, 248))
                    self.assertEqual(installed[cursor], int(row['insert_after'], 0))
                    cursor += 1
            original.append(word)
        self.assertEqual(cursor, len(installed))
        return original

    def test_quad_basis(self):
        from itertools import product
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires the private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1028)
        code = elf[start:start+1028]
        self.assertEqual(code, binary.read_bytes()[0x16abac:0x16afb0])
        caller = elf_slot_offset(elf, 0x1513d634, 4)
        self.assertEqual(struct.unpack_from('>I', elf, caller)[0], 0x0c000000 | ((ENTRY >> 2) & 0x3ffffff))
        table = struct.unpack_from('>65I', elf, elf_slot_offset(elf, 0x8009a220, 260))
        installed = struct.unpack('>257I', code)
        original = self.reverse_schedule(installed, root / 'retail_word_patches.us.csv')
        visited = set()
        sizes = [(0, 0), (3.5, -8), (0, 12), (-10, 0), (0.125, 20.25)]
        slopes = [(0, 0), (-0.25, 0.75), (2.5, -1.25)]
        for case in product((0, 1, 32, 63, 64, 65, 127, 128, 192, 255, -17, 320),
                            (0, 1), sizes, range(4), slopes):
            with self.subTest(case=case):
                retail = simulate(installed, table, *case)
                raw = simulate(original, table, *case)
                self.assertEqual(raw.calls, retail.calls)
                self.assertEqual(raw.result, retail.result)
                visited.update(retail.visits)
        self.assertEqual({i for i in range(257) if ENTRY + 4*i not in visited}, {79, 146, 251})
