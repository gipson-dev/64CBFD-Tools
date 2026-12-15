"""Affine inverse in func_150499A0, including retail store order and aliasing."""

import csv
import random
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
SRC, DST = 0x100000, 0x110000
STORE_ORDER = (0, 4, 8, 1, 5, 9, 2, 6, 10, 12, 13, 15, 3, 7, 11, 14)


def cases():
    yield [1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1.]
    yield [0., -1., 0., 0., 1., 0., 0., 0., 0., 0., -2., 0., 3., 4., -5., 1.]
    yield [1., 2., 3., 0., 0., 1., 4., 0., 0., 0., 1., 0., 1., -2., 7., 1.]
    yield [1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 2.**-20, 0., -2., 1., 4., 1.]
    rng = random.Random(0x150499A0)
    for _ in range(124):
        m = [floating(bits(rng.uniform(-1., 1.))) for i in range(16)]
        for i in (0, 5, 10):
            m[i] = floating(bits(rng.choice((-4., 4.))+m[i]))
        for i in (3, 7, 11):
            m[i] = 0.
        m[15] = 1.
        yield m


class InverseOracle(TimelineOracle):
    def __init__(self, matrix, alias=False):
        self.output = SRC if alias else DST
        self.r = [0]+[0xAC000000+i for i in range(1, 32)]
        self.r[4], self.r[5], self.r[29] = SRC, self.output, self.STACK
        self.before = self.r[:]
        self.f = [0]*32
        self.memory, self.writes = {}, []
        for i, x in enumerate(matrix):
            self.put(SRC+i*4, bits(x), 4)

    def execute(self, word):
        ft, fs, fd = word >> 16 & 31, word >> 11 & 31, word >> 6 & 31
        if word >> 21 == 0x230 and word & 63 == 3:
            self.f[fd] = bits(floating(self.f[fs])/floating(self.f[ft]))
        elif word >> 21 == 0x230 and word & 63 == 7:
            self.f[fd] = self.f[fs] ^ 0x80000000
        else:
            super().execute(word)

    def scan(self, words):
        if words[-2] != 0x03E00008:
            raise AssertionError('unexpected return')
        for i, word in enumerate(words):
            if i != len(words)-2:
                self.execute(word)
        if self.r[16:24] != self.before[16:24] or self.r[28:] != self.before[28:]:
            raise AssertionError('register preservation')
        if [p for p in self.writes if p[0] >= SRC] != [(self.output+i*4, 4) for i in STORE_ORDER]:
            raise AssertionError('unexpected matrix writes')
        return [self.get(self.output+i*4, 4) for i in range(16)]


class AffineInverseTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='affine-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (ROOT/'conker/src/game/generated_76E50.c').read_text()
        cls.fixture = 'typedef float f32;\n'+src[src.index('void func_150499A0('):]
        cls.retail = (ROOT/'conker/conker.us.bin').read_bytes()[0x76E50:0x770F0]
        cls.words = struct.unpack('>166I', cls.retail[:664])

    def test_compiler_and_padding(self):
        (self.path/'unit.c').write_text(self.fixture)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        raw, refs = payload(self.path/'unit.o', 'func_150499A0')
        self.assertFalse(refs)
        self.assertEqual(raw+bytes(8), self.retail)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_150499A0' for r in csv.DictReader(f)))

    def test_matrix_identity_and_fault_prefix(self):
        for m in cases():
            inv = list(map(floating, InverseOracle(m).scan(self.words)))
            for left, right in ((m, inv), (inv, m)):
                for i in range(4):
                    for j in range(4):
                        product = sum(left[4*i+k]*right[4*k+j] for k in range(4))
                        self.assertAlmostEqual(product, float(i == j), delta=2.e-5)
        guest = InverseOracle(m)
        del guest.memory[SRC+48]
        with self.assertRaises(KeyError):
            guest.scan(self.words)
        self.assertEqual([p for p in guest.writes if p[0] >= SRC], [(DST+i*4, 4) for i in STORE_ORDER[:9]])
        bad = list(self.words)
        bad[0] = 0
        with self.assertRaises(AssertionError):
            InverseOracle(m).scan(bad)

    def test_native_against_guest(self):
        rows = []
        for m in cases():
            data = list(map(bits, m))
            for alias in (False, True):
                data.extend(InverseOracle(m, alias).scan(self.words))
            rows.append('{' + ','.join(map(hex, data)) + '}')
        self.fixture += """
typedef unsigned int u32;
static const u32 cases[][48] = {
""" + ',\n'.join(rows) + """
};
"""
        self.run_host("""
    u32 src[18], dst[18], i, j, alias;
    for (i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
        for (alias=0; alias<2; ++alias) {
            u32 *output = alias ? src : dst;
            for (j=0; j<18; ++j) src[j]=dst[j]=0xdeadbeef;
            for (j=0; j<16; ++j) src[1+j]=cases[i][j];
            func_150499A0((f32 (*)[4])(src+1), (f32 (*)[4])(output+1));
            for (j=0; j<16; ++j) {
                if (output[1+j]!=cases[i][16+16*alias+j]) return 1;
                if (!alias && src[1+j]!=cases[i][j]) return 2;
            }
            if (output[0]!=0xdeadbeef || output[17]!=0xdeadbeef) return 3;
        }
    }
""")
