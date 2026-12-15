"""Texture-coordinate caching, buffer selection and scaling in func_1511BB04."""

import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating, signed
from tools.tests.test_game_vertex_pairs import VertexOracle
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
RECORD, SRC, LEFT, RIGHT, CACHE = 0x100000, 0x110000, 0x120000, 0x130000, 0x140000
ACTIVE = 0x800BE9C0
ALLOC = 0x10003C40


def cases():
    for count in (0, 1, 3, 8):
        for reused in (0, 1):
            for active in (0, 1):
                for scales in ((1., 1.), (2., 1.), (1., .5), (.5, 2.), (-2., -.5)):
                    yield count, reused, active, *scales


class TextureOracle(VertexOracle):
    """Use only the retail routine's instructions and model one allocation request."""

    def __init__(self, case):
        count, reused, active, scale_s, scale_t = case
        self.r = [0] + [0x5A000000+i for i in range(1, 32)]
        self.r[4:8] = RECORD, bits(7.75), bits(-8.5), bits(scale_s)
        self.r[29], self.r[31] = self.STACK, 0xDEAD0000
        self.before = self.r[:]
        self.f = [0] * 32
        self.memory = {}
        self.writes, self.events, self.visits = [], [], set()
        self.put(self.STACK+16, bits(scale_t), 4)
        self.put(ACTIVE, active, 1)
        for i, value in enumerate((.25, -.75, 2., 3.)):
            self.put(0x800A31D0+4*i, bits(value), 4)
        for i, value in enumerate((11, -7, 9, count)):
            self.put(RECORD+16+2*i, value, 2)
        for i, addr in enumerate((LEFT, RIGHT, SRC)):
            self.put(RECORD+32+4*i, addr, 4)
        self.put(RECORD+124, CACHE if reused else 0, 4)
        for i in range(72):
            self.put(SRC+2*i, 7*i-132, 2)
            self.put(LEFT+2*i, 0xD5D5, 2)
            self.put(RIGHT+2*i, 0xC6C6, 2)
        for i in range(18):
            self.put(CACHE+2*i, 31-9*i if reused else 0xABAB, 2)

    def execute(self, w):
        op, rs, rt, rd, sa, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31, w & 63
        if op == 0 and fn == 42:
            self.r[rd] = int(signed(self.r[rs]) < signed(self.r[rt]))
        elif (op, rs, fn) == (17, 16, 3):
            self.f[sa] = bits(floating(self.f[rd]) / floating(self.f[rt]))
        else:
            super().execute(w)

    def scan(self, words):
        pc = 0
        for _ in range(5000):
            self.visits.add(pc)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (6, 21) or (op, rs, rt) == (17, 8, 1):
                if op == 17:
                    take = self.condition
                elif op == 6:
                    take = signed(self.r[rs]) <= 0
                else:
                    take = self.r[rs] != self.r[rt]
                if take or op != 21:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = 0x1511BB04 + 4*(pc+2)
                self.execute(words[pc+1])
                if op == 0:
                    for i in (*range(16, 24), 29, 30, 31):
                        if self.r[i] != self.before[i]:
                            raise AssertionError('failed to restore register %d' % i)
                    return [self.get(addr+2*i, 2) for addr, size in
                            ((LEFT, 72), (RIGHT, 72), (CACHE, 18)) for i in range(size)]
                target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
                self.events.append((target, *self.r[4:8]))
                for i in (*range(1, 16), 24, 25):
                    self.r[i] = 0xBA000000+i
                self.f[:20] = [0x7FC00000]*20
                self.r[2] = CACHE
                pc += 2
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('texture loop exceeded instruction bound')


class TextureScaleTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='texture-scale-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (ROOT/'conker/src/game/generated_142560.c').read_text()
        start = src.index('extern f32 D_800A31D0,')
        cls.fixture = """
typedef unsigned char u8;
typedef signed short s16;
typedef unsigned short u16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
#define NULL 0
typedef union { struct { s16 ob[3]; u16 flag; s16 tc[2]; u8 data[4]; } v; long long align; } Vtx;
""" + src[start:src.index('\n}', src.index('void func_1511BB04('))+2] + '\n'
        cls.retail = (ROOT/'conker/conker.us.bin').read_bytes()[0x148FB4:0x1492A4]
        cls.words = struct.unpack('>188I', cls.retail)

    def test_compiler_and_relocations(self):
        (self.path/'unit.c').write_text(self.fixture)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        raw, refs = payload(self.path/'unit.o', 'func_1511BB04')
        self.assertEqual(len(refs), 11)
        symbols = {n: ALLOC if n == 'allocate_memory' else int(n[2:], 16)
                   for rows in refs.values() for _, n in rows}
        self.assertEqual(tuple(bound_blob(raw, refs, symbols)), self.words)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_1511BB04' for r in csv.DictReader(f)))

    def test_initialization_and_scaling(self):
        visited = set()
        for case in cases():
            count, reused, active, scale_s, scale_t = case
            guest = TextureOracle(case)
            actual = guest.scan(self.words)
            visited.update(guest.visits)
            self.assertEqual(guest.events, [] if reused else [(ALLOC, count*4, 1, 0, 0)])
            self.assertEqual(guest.get(RECORD+124, 4), CACHE)
            self.assertFalse(any(SRC <= a < LEFT for a, size in guest.writes))
            src = [7*i-132 for i in range(72)]
            cache = [31-9*i if reused else 0xABAB for i in range(18)]
            buffers = [[0xD5D5]*72, [0xC6C6]*72]
            for i in range(count):
                k = 8*i
                if not reused:
                    cache[2*i:2*i+2] = src[k+4:k+6]
                    for buf in buffers:
                        buf[k:k+8] = src[k:k+8]
                        for j, offset in enumerate((11, -7, 9)):
                            buf[k+j] += offset
                for j, shift, scale in ((0, 7., scale_s), (1, -50.25, scale_t)):
                    value = (cache[2*i+j] + shift - 1024.) / scale + 1024.
                    buffers[active][k+4+j] = int(value)
            self.assertEqual(actual, [v & 65535 for v in buffers[0]+buffers[1]+cache])
        self.assertEqual(visited, set(range(188)))

    def test_native_against_guest(self):
        rows = []
        for case in cases():
            n, reused, active, s, t = case
            data = [n, reused, active, bits(s), bits(t)] + TextureOracle(case).scan(self.words)
            rows.append('{' + ','.join(map(hex, data)) + '}')
        self.fixture += """
f32 D_800A31D0=.25f, D_800A31D4=-.75f, D_800A31D8=2.f, D_800A31DC=3.f;
u8 D_800BE9C0;
static s16 cache[18];
static int calls, size;
s32 allocate_memory(s32 n, s32 a, s32 b, s32 c) {
    calls += n==size && a==1 && !b && !c ? 1 : 10;
    return (s32)cache;
}
static const u32 cases[][167] = {
""" + ',\n'.join(rows) + """
};
"""
        self.run_host("""
    Vtx src[9], left[9], right[9];
    u32 record[32], i, j;
    u8 *r=(u8 *)record;
    for (i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
        const u32 *c=cases[i];
        u32 s=c[3], t=c[4];
        for (j=0; j<32; ++j) record[j]=0;
        *(s16 *)(r+16)=11; *(s16 *)(r+18)=-7; *(s16 *)(r+20)=9;
        *(u16 *)(r+22)=c[0];
        *(Vtx **)(r+32)=left; *(Vtx **)(r+36)=right; *(Vtx **)(r+40)=src;
        *(s16 **)(r+124)=c[1] ? cache : NULL;
        calls=0; size=4*c[0]; D_800BE9C0=c[2];
        for (j=0; j<72; ++j) {
            ((s16 *)src)[j]=7*(int)j-132;
            ((u16 *)left)[j]=0xd5d5; ((u16 *)right)[j]=0xc6c6;
        }
        for (j=0; j<18; ++j) cache[j]=c[1] ? 31-9*(int)j : 0xabab;
        func_1511BB04(r,7.75f,-8.5f,*(f32 *)&s,*(f32 *)&t);
        if (calls!=(c[1] ? 0 : 1) || *(s16 **)(r+124)!=cache) return 1;
        for (j=0; j<72; ++j) {
            if (((s16 *)src)[j]!=7*(int)j-132) return 2;
            if (((u16 *)left)[j]!=c[5+j] || ((u16 *)right)[j]!=c[77+j]) return 3;
        }
        for (j=0; j<18; ++j) if ((u16)cache[j]!=c[149+j]) return 4;
    }
""")
