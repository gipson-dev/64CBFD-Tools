"""Color-effect allocation and motion initialization at 0x150CCEB0."""

import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
RANDOM, CREATE, COPY = 0x150ADA68, 0x1513D524, 0x10022EC0
INPUT, EFFECT = 0x100000, 0x110000
CONSTANTS = {0x800A0710+4*i: (i-6)*0.125 for i in range(15)}
MOTION = [i for i in range(16) if i != 8]


def cases():
    for seed in range(16):
        for lifetime in (0, 32767, 32768, -1, 65538):
            for success in (False, True):
                yield seed, lifetime, success


class ColorOracle(TimelineOracle):
    """Execute the linked routine with a controlled RNG and allocation result."""

    def __init__(self, seed, lifetime, success):
        self.seed, self.success = seed, success
        self.r = [0] + [0xA5000000+i for i in range(1, 32)]
        self.r[4:7] = INPUT, seed*17, 255-seed*17
        self.r[29], self.r[31] = self.STACK, 0xDEAD0000
        self.before = self.r[:]
        self.f = [0]*32
        self.memory = {}
        self.events, self.writes, self.visits = [], [], set()
        for addr in range(self.STACK-208, self.STACK+12):
            self.put(addr, 0xA5, 1)
        for i in (*range(8), 10, 11, 12):
            self.put(INPUT+4*i, bits(i-3.25), 4)
        self.put(INPUT+32, 0x1180FE42, 4)
        self.put(INPUT+36, lifetime, 4)
        for addr, value in CONSTANTS.items():
            self.put(addr, bits(value), 4)

    def call(self, target):
        args = self.r[4:8]
        sp = self.r[29]
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBA000000+i
        self.f[:20] = [0x7FC00000]*20
        if target == RANDOM:
            self.f[0] = bits(((self.seed+len(self.events)*3) % 16)/16)
        elif target == CREATE:
            self.args = args[1:] + [self.get(sp+i, 4) for i in range(16, 36, 4)]
            self.request = bytes(self.memory[args[0]+i] for i in range(88))
            self.r[2] = EFFECT if self.success else 0
        elif target == COPY:
            dest, src, size = args[:3]
            if (dest, src, size) != (EFFECT+0x110, sp+0x34, 64):
                raise AssertionError(args)
            for i in range(size):
                self.memory[dest+i] = self.memory[src+i]
            self.r[2] = dest
        else:
            raise AssertionError(hex(target))
        self.events.append(target)

    def scan(self, words):
        pc = 0
        while pc < len(words):
            self.visits.add(pc)
            w = words[pc]
            if w >> 26 in (3, 4) or w == 0x03E00008:
                self.visits.add(pc+1)
                if w >> 26 == 3:
                    self.r[31] = 0x150CCEB0 + 4*(pc+2)
                take = self.r[w >> 21 & 31] == self.r[w >> 16 & 31]
                self.execute(words[pc+1])
                if w == 0x03E00008:
                    return self.r[2]
                if w >> 26 == 3:
                    self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                elif take:
                    if not 0 < (w & 65535) < 16:
                        raise AssertionError('unexpected allocation branch')
                    pc += 1 + (w & 65535)
                    continue
                pc += 2
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('no return')


class ColorEffectTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='color-effect-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (ROOT/'conker/src/game/generated_FA360.c').read_text()
        start = src.index('typedef vertex EffectPosition;')
        end = src.index('\n}', src.index('void *func_150CCEB0('))+2
        cls.fixture = """typedef unsigned char u8;
typedef signed short s16;
typedef unsigned short u16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
#define NULL 0
typedef struct { f32 x, y, z; } vertex;
""" + src[start:end] + '\n'
        cls.words = struct.unpack('>179I', (ROOT/'conker/conker.us.bin').read_bytes()[0xFA360:0xFA62C])

    def test_compiler_and_relocations(self):
        (self.path/'unit.c').write_text(self.fixture)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        raw, refs = payload(self.path/'unit.o', 'func_150CCEB0')
        self.assertEqual(len(refs), 42)
        symbols = {f'D_{addr:08X}': addr for addr in CONSTANTS}
        symbols.update(func_150ADA68=RANDOM, func_1513D524=CREATE, memcpy=COPY)
        self.assertEqual(tuple(bound_blob(raw, refs, symbols)), self.words)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as stream:
            self.assertFalse(any(row['function'] == 'func_150CCEB0' for row in csv.DictReader(stream)))

    def test_allocation_and_copy(self):
        visits = set()
        for seed, lifetime, success in cases():
            g = ColorOracle(seed, lifetime, success)
            self.assertEqual(g.scan(self.words), EFFECT if success else 0)
            self.assertEqual(g.events, [RANDOM]*10 + [CREATE] + [COPY]*success)
            self.assertEqual(g.args, [19, 30, 0, 17, 0, 64, seed*17, 255-seed*17])
            self.assertEqual(g.request[:8], struct.pack('>BBHHH', 87, 165, 0x2D03, lifetime & 65535, 0xA5A5))
            self.assertEqual(g.request[8:20], bytes(8)+bytes.fromhex('1180feff'))
            self.assertEqual(g.request[20:40], struct.pack('>5f', 6.75, 7.75, -3.25, -2.25, -1.25))
            self.assertEqual(g.request[52:], bytes(12)+bytes.fromhex('000c03e142ff0006')+bytes([165])*16)
            if success:
                self.assertEqual(g.get(EFFECT+0x130, 4), 0xA5A5A5A5)
            self.assertTrue(all(g.STACK-208 <= a and a+n <= g.STACK+12 for a, n in g.writes))
            for reg in (*range(16, 24), 29, 30, 31):
                self.assertEqual(g.r[reg], g.before[reg])
            visits.update(g.visits)
        self.assertEqual(visits, set(range(179)))

    def test_native_against_guest(self):
        expected = []
        for seed in range(16):
            g = ColorOracle(seed, 0, True)
            g.scan(self.words)
            rotation = list(struct.unpack('>3I', g.request[40:52]))
            motion = [g.get(EFFECT+0x110+4*i, 4) for i in MOTION]
            expected.append('{' + ','.join(hex(n) for n in rotation+motion) + '}')
        self.fixture += ''.join(f'f32 D_{addr:08X} = {value}f;\n' for addr, value in CONSTANTS.items())
        self.fixture += 'static const u32 want[16][18] = {' + ','.join(expected) + '};\n'
        self.fixture += """
static int seed, life, success, draws, requests, copies, error;
static u8 storage[0x150];
static u32 word(f32 x) { union { f32 f; u32 u; } v; v.f = x; return v.u; }
f32 func_150ADA68(void) {
    if (requests) error = 1;
    return ((seed + draws++ * 3) % 16) / 16.0f;
}
void *func_1513D524(void *p, u8 kind, u8 mode, u8 first, u8 setup, u8 variant,
                    s32 size, u8 channel, s32 context) {
    ColorEffectRequest *r = p;
    requests++;
    if (draws != 10 || kind != 19 || mode != 30 || first || setup != 17 || variant ||
        size != 64 || channel != seed*17 || context != 255-seed*17 ||
        r->kind != 87 || r->mode != 0x2D03 || r->duration != (s16)life ||
        r->value || r->flags || r->red != 17 || r->green != 128 ||
        r->blue != 254 || r->alpha != 255 || r->allocationFlags != 0xC03E1 ||
        r->first != 66 || r->second != 255 || r->variant || r->setup != 6 ||
        r->position.x != -3.25f || r->position.y != -2.25f || r->position.z != -1.25f ||
        r->size.first != 6.75f || r->size.second != 7.75f ||
        r->velocity.x || r->velocity.y || r->velocity.z ||
        word(r->rotation.x) != want[seed][0] || word(r->rotation.y) != want[seed][1] ||
        word(r->rotation.z) != want[seed][2]) error = 2;
    return success ? storage : NULL;
}
void *memcpy(void *out, const void *src, u32 n) {
    const ColorEffectMotion *m = src;
    f32 values[] = {m->direction.v[0], m->direction.v[1], m->direction.v[2],
        m->verticalAcceleration, m->damping, m->spin.x, m->spin.y, m->spin.z,
        m->rotation.x, m->rotation.y, m->rotation.z, m->phase, m->phaseRate,
        m->angleRange, m->minimumYVelocity};
    copies++;
    if (!success || requests != 1 || out != storage+0x110 || n != 64) error = 3;
    for (int i = 0; i < 15; i++) if (word(values[i]) != want[seed][3+i]) error = 4;
    return out;
}
"""
        self.run_host("""
    int lives[] = {0, 32767, 32768, -1, 65538};
    ColorEffectPacket packet = {{-3.25f, -2.25f, -1.25f}, {{-.25f, .75f, 1.75f}},
        2.75f, 3.75f, {17, 128, 254, 66}, 0, {6.75f, 7.75f}, 8.75f, {0}};
    if (sizeof(packet) != 56 || sizeof(ColorEffectRequest) != 88 ||
        sizeof(ColorEffectMotion) != 64) return 5;
    for (seed = 0; seed < 16; seed++) for (int i = 0; i < 5; i++) {
        life = packet.lifetime = lives[i];
        for (success = 0; success < 2; success++) {
            draws = requests = copies = 0;
            void *result = func_150CCEB0(&packet, seed*17, 255-seed*17);
            if (error) return error;
            if (result != (success ? storage : NULL) || draws != 10 ||
                requests != 1 || copies != success) return 6;
        }
    }
""")
