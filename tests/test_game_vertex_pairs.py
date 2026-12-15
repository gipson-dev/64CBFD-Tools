"""Check paired vertex stores, helper arguments and angle reversal in func_15165C80."""

import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating, signed
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
POS, SPEED, VERT, INDEX = 0x100000, 0x100004, 0x110000, 0x120000
HELPERS = (0x150AD78C, 0x150AD780)


def cases():
    for n in (*range(13), 15, 16, 17, 254, 255):
        for pos, speed, ticks in ((0, .5, 0), (2, -.5, -1), (3, .5, 2),
                                  (-3, -.5, 2), (3, .5, 4), (-3, -.5, 4)):
            yield n, pos, speed, ticks, (-9.5 if n % 2 else 11.5)


class VertexOracle(TimelineOracle):
    """Only the integer and float operations used here, with stubbed sample functions."""

    def __init__(self, case):
        n, pos, speed, ticks, scale = case
        self.r = [0] + [0x5A000000+i for i in range(1, 32)]
        self.r[4:8] = POS, VERT, bits(scale), SPEED
        self.r[29], self.r[31] = self.STACK, 0xDEAD0000
        self.before = self.r[:]
        self.f = [0] * 32
        self.memory = {VERT+i: 0xD5 for i in range(128)}
        self.writes, self.events, self.visits = [], [], set()
        for i, val in enumerate((bits(4), bits(-4), INDEX, n)):
            self.put(self.STACK+16+i*4, val, 4)
        self.put(POS, bits(pos), 4)
        self.put(SPEED, bits(speed), 4)
        self.put(self.TICKS, ticks, 4)
        self.put(0x800A6C70, bits(.125), 4)
        # Leave an odd trailing index unmapped so any read fails.
        for i in range(n & ~1):
            self.put(INDEX+i, (3*i+1) % 7, 1)

    def execute(self, w):
        op, rs, rt, rd, sa, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31, w & 63
        if op == 0 and fn == 3:
            self.r[rd] = (signed(self.r[rt]) >> sa) & 0xFFFFFFFF
        elif (op, rs, fn) == (17, 20, 32):
            self.f[sa] = bits(signed(self.f[rd]))
        elif (op, rs, fn) == (17, 16, 13):
            self.f[sa] = int(floating(self.f[rd])) & 0xFFFFFFFF
        elif (op, rs, fn) == (17, 16, 7):
            self.f[sa] = self.f[rd] ^ 0x80000000
        else:
            super().execute(w)

    def scan(self, words):
        pc = 0
        for _ in range(5000):
            self.visits.add(pc)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 6) or (op, rs, rt) == (17, 8, 2):
                if op == 17:
                    take = not self.condition
                elif op == 6:
                    take = signed(self.r[rs]) <= 0
                else:
                    take = (self.r[rs] == self.r[rt]) == (op == 4)
                if take or op != 17:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = 0x15165C80 + 4*(pc+2)
                self.execute(words[pc+1])
                if op == 0:
                    for i in (*range(16, 24), 29, 30, 31):
                        if self.r[i] != self.before[i]:
                            raise AssertionError('failed to restore register %d' % i)
                    return [self.get(POS, 4), self.get(SPEED, 4)] + [
                        self.get(VERT+i, 2) for i in range(0, 128, 2)]
                target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
                self.events.append((target, self.f[12]))
                for i in (*range(1, 16), 24, 25):
                    self.r[i] = 0xBA000000+i
                self.f[:20] = [0x7FC00000]*20
                self.f[0] = bits((.75, -.5)[HELPERS.index(target)])
                pc += 2
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('vertex loop exceeded instruction bound')


class VertexPairTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='vertex-pairs-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (ROOT/'conker/src/game/generated_193130.c').read_text()
        cls.fixture = """
typedef unsigned char u8;
typedef signed short s16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
typedef union { struct { s16 ob[3]; u8 data[10]; } v; long long align; } Vtx;
""" + src[src.index('extern f32 D_800A6C70;'):]
        cls.retail = (ROOT/'conker/conker.us.bin').read_bytes()[0x193130:0x193420]
        cls.words = struct.unpack('>186I', cls.retail[:744])

    def test_compiler_and_padding(self):
        (self.path/'unit.c').write_text(self.fixture)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        raw, refs = payload(self.path/'unit.o', 'func_15165C80')
        self.assertEqual(len(refs), 6)
        self.assertEqual(struct.pack('>186I', *bound_blob(raw, refs))+bytes(8), self.retail)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_15165C80' for r in csv.DictReader(f)))

    def test_pair_order_and_angle_limits(self):
        visited = set()
        for case in cases():
            n, pos, speed, ticks, scale = case
            oracle = VertexOracle(case)
            result = oracle.scan(self.words)
            visited.update(oracle.visits)
            self.assertEqual(oracle.events, [(h, bits(pos*.125)) for h in HELPERS])
            v = [0xD5D5]*64
            stores = []
            half = n // 2
            for i in range(half):
                for j, x in ((i, .5), (i+half, -.5)):
                    k = (3*j+1) % 7
                    v[8*k:8*k+2] = [int(scale*x) & 65535, int(scale*.75) & 65535]
                    stores.extend([(VERT+16*k, 2), (VERT+16*k+2, 2)])
            pos += speed*ticks
            stores.append((POS, 4))
            if abs(pos) >= 4:
                speed = -speed
                pos = max(-4, min(4, pos))
                stores.extend([(SPEED, 4), (POS, 4)])
            self.assertEqual([p for p in oracle.writes if p[0] >= POS], stores)
            self.assertEqual(result, [bits(pos), bits(speed), *v])
        # Both branches bypass the duplicate minimum load at 0x15165F30.
        self.assertEqual(self.words[172], self.words[167])
        self.assertEqual(visited, set(range(186)) - {172})

    def test_native_against_guest(self):
        rows = []
        for case in cases():
            n, pos, speed, ticks, scale = case
            data = [n, bits(pos), bits(speed), ticks & 0xFFFFFFFF, bits(scale)]
            data.extend(VertexOracle(case).scan(self.words))
            rows.append('{' + ','.join(map(hex, data)) + '}')
        self.fixture += """
f32 D_800A6C70 = 0.125f;
s32 D_800BE9E4;
static int calls;
static f32 angle;
f32 func_150AD78C(f32 a) { calls = calls == 0 && a == angle ? 1 : -1; return .75f; }
f32 func_150AD780(f32 a) { calls = calls == 1 && a == angle ? 2 : -1; return -.5f; }
static const u32 cases[][71] = {
""" + ',\n'.join(rows) + """
};
"""
        self.run_host("""
    Vtx vertices[10];
    u8 indices[256];
    u32 i, j;
    for (i=0; i<256; ++i) indices[i] = (3*i+1)%7;
    for (i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
        const u32 *c = cases[i];
        u32 pos = c[1], speed = c[2], scale = c[4];
        D_800BE9E4 = (s32)c[3];
        calls = 0;
        angle = *(f32 *)&pos * .125f;
        for (j=0; j<sizeof(vertices); ++j) ((u8 *)vertices)[j]=0xd5;
        func_15165C80((f32 *)&pos, vertices+1, *(f32 *)&scale, (f32 *)&speed, 4, -4, indices, c[0]);
        if (calls!=2 || pos!=c[5] || speed!=c[6]) return 1;
        for (j=0; j<80; ++j) {
            u32 want = j<8 || j>=72 ? 0xd5d5 : c[7+j-8];
            if (((unsigned short *)vertices)[j]!=want) return 2;
        }
        for (j=0; j<256; ++j) if (indices[j]!=(3*j+1)%7) return 3;
    }
""")
