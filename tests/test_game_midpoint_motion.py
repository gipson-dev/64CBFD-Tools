"""Per-tick damping, midpoint integration and both actor update wrappers."""

import csv
import subprocess
from collections import Counter
import random
import struct
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x1514BF9C
STEP, RECIPROCAL, TICKS = 0x800BE9A4, 0x800BE9A8, 0x800BE9E4
ACTOR = 0x100000
POSITION, VELOCITY = 0x34, 0x148


def single(x):
    return floating(bits(x))


def cases():
    rng = random.Random(ENTRY)
    for ticks in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 17):
        for damping in (0., 1., -0.5, single(0.87591), single(1.03125)):
            for dt, inv in ((0., 0.), (1., 1.), (single(1. / 3), 3.), (-0.625, 1.125)):
                start = [single(rng.uniform(-800, 800)) for _ in range(7)]
                position, old, accel = start[:3], start[3:6], start[6]
                velocity = old[:]
                for _ in range(ticks):
                    velocity = [single(v*damping) for v in velocity]
                velocity[1] = single(velocity[1]+single(dt*accel))
                change = [single(single(v-u)*inv) for v, u in zip(velocity, old)]
                mid = [single(u+single(single(0.5*d)*dt)) for u, d in zip(old, change)]
                final = [single(x+single(v*dt)) for x, v in zip(position, mid)]
                yield ticks, dt, inv, start+[damping], final+velocity


def actor_image(values):
    raw = bytearray([0xD5]*0x180)
    struct.pack_into('>3f', raw, POSITION, *values[:3])
    struct.pack_into('>5f', raw, VELOCITY, *values[3:])
    return raw


class MotionOracle(TimelineOracle):
    def __init__(self, code, ticks, dt, inv, values):
        super().__init__({})
        self.r[4] = ACTOR
        self.code = code
        self.put(TICKS, ticks, 4)
        self.put(STEP, bits(dt), 4)
        self.put(RECIPROCAL, bits(inv), 4)
        self.memory.update({ACTOR+i: x for i, x in enumerate(actor_image(values))})

    def scan(self):
        pc = 0
        for _ in range(1000):
            self.visits.add(pc)
            word = self.code[pc]
            op, rs, rt = word >> 26, (word >> 21) & 31, (word >> 16) & 31
            if op in (4, 5):
                taken = (self.r[rs] == self.r[rt]) == (op == 4)
                offset = (word & 0x7FFF) - (word & 0x8000)
                self.visits.add(pc+1)
                self.execute(self.code[pc+1])
                pc += 1+offset if taken else 2
            elif word == 0x03E00008:
                self.visits.add(pc+1)
                self.execute(self.code[pc+1])
                if self.r[16:24] != self.before[16:24] or self.r[28:] != self.before[28:]:
                    raise AssertionError('callee-saved state')
                return bytes(self.memory[ACTOR+i] for i in range(0x180))
            else:
                self.execute(word)
                pc += 1
        raise AssertionError('tick loop exceeded budget')


class MidpointMotionTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='motion-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        cls.source = (ROOT/'conker/src/game/generated_176A00.c').read_text()
        cls.rom = (ROOT/'conker/conker.us.bin').read_bytes()[0x17944C:0x179708]
        cls.gold = struct.unpack('>175I', cls.rom)
        fragment = cls.source[cls.source.index('extern f32 D_800BE9A8;'):
                              cls.source.index('s32 func_1514C258(')]
        types = """typedef unsigned char u8; typedef int s32; typedef unsigned int u32;
typedef float f32; typedef struct { f32 unk0,unk4,unk8; } struct17;
extern s32 D_800BE9E4; extern f32 D_800BE9A4;
"""
        (cls.path/'unit.c').write_text(types+fragment)
        cc = ROOT/'ido/ido5.3_recomp/cc'
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        p = subprocess.run([str(cc), *args.split()], cwd=cls.path, capture_output=True, check=True)
        if p.stdout or p.stderr:
            raise AssertionError(p.stdout+p.stderr)
        cls.data, cls.refs = payload(cls.path/'unit.o', 'func_1514BF9C')
        cls.symbols = {'D_800BE9E4': TICKS, 'D_800BE9A4': STEP, 'D_800BE9A8': RECIPROCAL}
        cls.raw = bound_blob(cls.data, cls.refs, cls.symbols)

    def test_closed_schedule(self):
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            rows = [x for x in csv.DictReader(f) if x['function'] == 'func_1514BF9C']
        self.assertEqual(len(self.raw), 175)
        self.assertEqual(sorted(self.refs), [12, 36, 480, 484, 520, 536])
        self.assertEqual([int(x['offset'], 0)//4 for x in rows], list(range(120, 131)))
        raw = bytearray(self.data)
        refs = dict(self.refs)
        before, after = [], []
        for row in rows:
            offset = int(row['offset'], 0)
            word = struct.unpack_from('>I', raw, offset)[0]
            binding = ':'.join(refs.pop(offset)[0]) if offset in refs else '-'
            self.assertEqual((word, binding), (int(row['expected'], 0), row['expected_relocations']))
            self.assertEqual((row['omit'], row['insert_after']), ('false', ''))
            before.append((word, binding))
            value, relocation = int(row['replacement'], 0), row['replacement_relocations']
            after.append((value, relocation))
            struct.pack_into('>I', raw, offset, value)
            if relocation != '-':
                refs[offset] = [tuple(relocation.split(':'))]
        self.assertEqual(Counter(before), Counter(after))
        self.assertEqual(tuple(bound_blob(raw, refs, self.symbols)), self.gold)

    def test_guest_position_velocity_and_order(self):
        for code in (self.gold, self.raw):
            covered = set()
            for ticks, dt, inv, values, final in cases():
                guest = MotionOracle(code, ticks, dt, inv, values)
                self.assertEqual(guest.scan(), actor_image(final+values[6:]))
                addresses = [a-ACTOR for a, n in guest.writes if a >= ACTOR]
                self.assertEqual(addresses, [328, 332, 336]*ticks + [332, 52, 56, 60])
                covered.update(guest.visits)
            self.assertEqual(covered, set(range(175)))
        wrong = list(self.gold)
        wrong[120] ^= 0x80
        guest = MotionOracle(wrong, ticks, dt, inv, values)
        self.assertNotEqual(guest.scan(), actor_image(final+values[6:]))

    def test_native_wrappers(self):
        body = self.source[self.source.index('extern f32 D_800BE9A8;'):
                           self.source.index('s32 func_1514C2B8(')]
        rows = []
        for ticks, dt, inv, values, final in cases():
            words = [ticks] + list(map(bits, [dt, inv]+values+final))
            rows.append('{' + ','.join(hex(x) for x in words) + '}')
        self.fixture = """
typedef unsigned char u8; typedef int s32; typedef unsigned int u32; typedef float f32;
typedef struct { f32 unk0,unk4,unk8; } struct17;
s32 D_800BE9E4;
f32 D_800BE9A4, D_800BE9A8;
static u32 actor[96], phase, error;
static s32 func_1514BE20(u8 *p) {
    if (phase!=1 || p!=(u8 *)actor) error=1;
    phase=3; return 0;
}
static void func_1514BF50(u8 *p) {
    if (phase!=2 || p!=(u8 *)actor) error=1;
    phase=3;
}
static const u32 cases[][17]={
""" + ',\n'.join(rows) + '};\n' + body
        self.run_host("""
    u32 i,j,k,expected;
    for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++) for(j=1;j<=2;j++) {
        const u32 *c=cases[i];
        D_800BE9E4=c[0]; *(u32 *)&D_800BE9A4=c[1]; *(u32 *)&D_800BE9A8=c[2];
        for(k=0;k<96;k++) actor[k]=0xD5D5D5D5;
        for(k=0;k<3;k++) actor[13+k]=c[3+k];
        for(k=0;k<5;k++) actor[82+k]=c[6+k];
        phase=j;
        if ((j==1 ? func_1514C258((s32)actor) : func_1514C288((s32)actor))!=1) return 1;
        if (phase!=3 || error) return 2;
        for(k=0;k<96;k++) {
            expected=0xD5D5D5D5;
            if (k>=13 && k<16) expected=c[11+k-13];
            if (k>=82 && k<85) expected=c[14+k-82];
            if (k==85 || k==86) expected=c[9+k-85];
            if (actor[k]!=expected) return 3;
        }
    }
""")
