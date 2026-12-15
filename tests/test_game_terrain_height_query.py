"""Check the 16-byte hit scan in C, retail MIPS and the linked image."""

import csv
import random
import re
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating, signed
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
ENTRY, HITS, OUTPUT = 0x1510F8D8, 0x800D3300, 0x18000
SYMBOLS = {'func_1510F800': 0x1510F800, 'func_150A3A70': 0x150A3A70, 'D_800D3300': HITS}
NAME = 'func_1510F8D8'
TYPES = """typedef int s32; typedef unsigned int u32; typedef unsigned char u8;
typedef float f32;
#define NULL 0
extern s32 D_800D3300[];
void func_1510F800(s32);
s32 func_150A3A70(s32, s32);
"""


def samples():
    yield 0, []
    yield 100, [-257]
    yield 0, [512, 256, 256]
    yield -1, [-512, -255, -257, -257]
    yield 1, [2048, 257, 0, 256, 256, 512, -1024]
    yield 0x7FFFFFFF, [0, 1, 1024, 0x7FFFFFFF]
    yield -0x80000000, [1, 0, -1, -0x80000000]
    rng = random.Random(ENTRY)
    for count in range(1, 18):
        for _ in range(12):
            yield rng.randrange(-5, 6), [rng.randrange(-4096, 4097) for _ in range(count)]


def reference(y, heights):
    if not heights:
        return -10000, 0x1234
    # Round both operations to single precision before comparing the distances.
    scaled = [floating(bits(h)) / 256 for h in heights]
    delta = [floating(bits(floating(bits(y)) - h)) for h in scaled]
    below = [i for i, d in enumerate(delta) if d >= 0]
    index = min(below, key=delta.__getitem__) if below else max(range(len(delta)), key=delta.__getitem__)
    return int(scaled[index]), 0x1000 + 4*index


class GroundScan(TimelineOracle):
    """Interpret only the additional instructions used by this query."""

    def execute(self, word):
        op, rs, rt = word >> 26, word >> 21 & 31, word >> 16 & 31
        fs, fd = word >> 11 & 31, word >> 6 & 31
        if op == 10:
            self.r[rt] = int(signed(self.r[rs]) < signed(word << 16 & 0xFFFFFFFF) >> 16)
        elif op == 17 and rs == 20 and word & 63 == 32:
            self.f[fd] = bits(signed(self.f[fs]))
        elif op == 17 and rs == 16 and word & 63 == 13:
            self.f[fd] = int(floating(self.f[fs])) & 0xFFFFFFFF
        else:
            super().execute(word)

    def simulate(self, words, y, heights, output, visits):
        self.r[4:8] = [0x12345678, y & 0xFFFFFFFF, 0xFEDCBA98, output]
        self.put(OUTPUT, 0x1234, 4)
        calls = []
        pc = 0
        for _ in range(3000):
            visits.add(pc)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 20, 21) or (op == 17 and rs == 8):
                if op == 17:
                    taken, likely = self.condition == bool(rt & 1), rt & 2
                else:
                    taken = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                    likely = op >= 20
                if taken or not likely:
                    visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + (signed(w << 16 & 0xFFFFFFFF) >> 16) if taken else 2
            elif op == 3:
                self.r[31] = ENTRY + 4*(pc+2)
                visits.add(pc+1)
                self.execute(words[pc+1])
                target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
                calls.append((target, self.r[4], self.r[5] if len(calls) else None))
                if target == 0x150A3A70:
                    for i, h in enumerate(heights):
                        self.put(HITS+16*i, h, 4)
                        self.put(HITS+16*i+4, 0x1000+4*i, 4)
                self.r[1:16] = [0xBAD00000] * 15
                self.r[2] = len(heights)
                pc += 2
            elif w == 0x03E00008:
                visits.add(pc+1)
                self.execute(words[pc+1])
                if self.r[16:24] != self.before[16:24] or self.r[28:] != self.before[28:]:
                    raise AssertionError('saved registers')
                return signed(self.r[2]), self.get(OUTPUT, 4), calls, self.writes
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('did not return')


class TerrainHeightTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='ground-query-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        source = (ROOT/'conker/src/game/generated_13BB20.c').read_text()
        cls.body = re.search(r's32 func_1510F8D8\([^;{}]*\) \{\n.*?\n\}', source, re.S)[0]
        cls.rom = (ROOT/'conker/conker.us.bin').read_bytes()[0x13CD88:0x13D0E4]

    def test_compact_and_installed_body(self):
        (self.path/'unit.c').write_text(TYPES + self.body + '\n')
        cc = ROOT/'ido/ido5.3_recomp/cc'
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        proc = subprocess.run([str(cc), *args.split()], cwd=self.path, capture_output=True, check=True)
        self.assertEqual(proc.stdout + proc.stderr, b'')
        data, refs = payload(self.path/'unit.o', NAME)
        self.assertEqual(set(refs), {24, 36, 60, 64})
        self.assertEqual(struct.pack('>215I', *bound_blob(data, refs, SYMBOLS)), self.rom)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(row['function'] == NAME for row in csv.DictReader(f)))
        elf = (ROOT/'conker/build/conker.us.elf').read_bytes()
        at = elf_slot_offset(elf, ENTRY, len(data))
        self.assertEqual(elf[at:at+len(data)], self.rom)

    def test_retail_selection_and_store(self):
        words = struct.unpack('>215I', self.rom)
        visits = set()
        for y, heights in samples():
            result, surface = reference(y, heights)
            for out in (0, OUTPUT):
                guest = GroundScan({})
                answer, actual, calls, writes = guest.simulate(words, y, heights, out, visits)
                self.assertEqual(calls, [(0x1510F800, 0, None), (0x150A3A70, 0x12345678, 0xFEDCBA98)])
                self.assertEqual((answer, actual), (result, surface if out else 0x1234))
                self.assertEqual([(a, s) for a, s in writes if not guest.STACK-24 <= a < guest.STACK+16],
                                 [(OUTPUT, 4)] if out and heights else [])
        self.assertEqual(visits, set(range(len(words))))

    def test_native_selection_and_output(self):
        self.fixture = TYPES + """
s32 D_800D3300[17*4], count, phase;
void func_1510F800(s32 context) { phase = context == 0 ? 1 : -1; }
s32 func_150A3A70(s32 x, s32 z) {
    phase = phase == 1 && x == 0x12345678 && (u32)z == 0xFEDCBA98 ? 2 : -1;
    return count;
}
""" + self.body + """
static const struct { s32 y, n, h[17], result; u32 surface; } cases[] = {
"""
        for y, heights in samples():
            result, surface = reference(y, heights)
            self.fixture += '{%d,%d,{%s},%d,%d},\n' % (y, len(heights), ','.join(map(str, heights)) or '0',
                                                        result, surface)
        self.fixture += '};\n'
        self.run_host("""
    u32 i;
    s32 j;
    u8 *out;
    for (i = 0; i < sizeof(cases)/sizeof(cases[0]); i++) {
        count = cases[i].n;
        for (j = 0; j < count; j++) {
            D_800D3300[4*j] = cases[i].h[j];
            D_800D3300[4*j+1] = 0x1000 + 4*j;
        }
        out = (u8 *)0x1234;
        if (func_1510F8D8(0x12345678, cases[i].y, (s32)0xFEDCBA98, &out) != cases[i].result
            || (u32)out != cases[i].surface || phase != 2) return 1;
        phase = 0;
        if (func_1510F8D8(0x12345678, cases[i].y, (s32)0xFEDCBA98, NULL) != cases[i].result
            || phase != 2) return 2;
    }
    D_800D3300[0] = 512;
    D_800D3300[1] = 768;
    count = 1;
    if (func_1510F8D8(0x12345678, 0, (s32)0xFEDCBA98, (u8 **)D_800D3300) != 3) return 3;
""")
