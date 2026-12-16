"""Preset 44 distance spring, state handoff and exact callback binding."""
import math
import csv
import itertools
import struct
import tempfile
import unittest
from pathlib import Path
from typing import NamedTuple

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests import test_game_random_dispatch as native

from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode

ENTRY, ANGLE, BOUNCE = 0x150EB614, 0x15048A70, 0x15117770
ACTOR, MODEL, PLAYER, STEP = 0x30000, 0x40000, 0x800CC2D0, 0x800BE9E4
PARAMS = 0x800A14DC


def bits(x):
    return struct.unpack('>I', struct.pack('>f', x))[0]


def flt(x):
    return struct.unpack('>f', struct.pack('>I', x))[0]


def f32(x):
    return flt(bits(x))


class Case(NamedTuple):
    state: int
    track: int
    switch: int
    phase: int
    angle: float
    speed: float
    dt: int
    xyz: tuple
    move: int


def cases():
    points = [(0, 0, 0), (-8, 5, 13), (-32768, 0, 32767), (1, 2, 743)]
    values = [(-40., 0.), (359., 2.), (-1., -3.), (140., 1.), (320., 0.),
              (-39.995, 0.), (0., 0.), (360., 0.), (320., .25), (124.7, -2.25), (-42., 1.),
              (-39.9895, 0.)]
    for state, track, switch, phase in itertools.product(range(4), range(2), range(2), (0, 8)):
        for i, (angle, speed) in enumerate(values):
            yield Case(state, track, switch, phase, angle, speed, (1, 2, -1)[i % 3],
                       points[i % 4], i % 2)


def fixture(c):
    m = {STACK+i: (i+57) & 255 for i in range(-128, 64)}
    m.update({ACTOR+i: (i*13+31) & 255 for i in range(160)})
    for i, v in enumerate(c.xyz):
        put(m, ACTOR+16+i*2, v, 2)
        put(m, PLAYER+20+i*4, bits(i+1.))
    put(m, PLAYER+0x31C, MODEL)
    put(m, MODEL+0x57, c.switch, 1)
    put(m, ACTOR+0x38, ENTRY)
    put(m, ACTOR+60, 123)
    put(m, ACTOR+0x73, 0xb4 | c.state, 1)
    put(m, ACTOR+0x4f, 0xc2 | c.track*4, 1)
    for off, v in [(0, c.angle), (124, .75), (128, .125), (132, c.speed)]:
        put(m, ACTOR+off, bits(v))
    put(m, STEP, c.dt)
    for i, v in enumerate((0x3e99999a, 0x3c311fd4, 0x3c23d70a)):
        put(m, PARAMS+i*4, v)
    return m


def bounce(m, c):
    # A provider can change the upper flags even when the angle is stationary.
    m[ACTOR+115] ^= 0x40
    if c.move:
        put(m, ACTOR, bits(9.5))


def expected(initial, c):
    m, calls = dict(initial), []
    angle, speed = f32(c.angle), f32(c.speed)
    if c.state == 3:
        return m, calls
    if c.state == 2:
        calls.append((BOUNCE, (ACTOR,)))
        bounce(m, c)
        if flt(read(m, ACTOR)) == angle:
            m[ACTOR+115] |= 3
            put(m, ACTOR, 0)
        return m, calls
    damp, gain, target = .75, .125, -40.
    if c.track:
        if c.switch:
            m[ACTOR+115] = 0xb6
            put(m, ACTOR+60, 0)
            damp, gain, speed = .5, f32(.3), 0.
            for off, v in [(124, damp), (128, gain), (132, speed)]:
                put(m, ACTOR+off, bits(v))
        x, y, z = (f32((v-i-1)**2) for i, v in enumerate(c.xyz))
        distance = min(740., f32(math.sqrt(f32(f32(x+y)+z))))
        target = f32(f32(distance*f32(8/740))-40.)
    if angle != target or speed != 0:
        angle = f32(angle + f32(speed*c.dt))
        calls.append((ANGLE, (bits(angle), bits(target))))
        a, b = angle, target
        if f32(a-b) > 180:
            a = f32(a-360)
        elif f32(a-b) <= -180:
            b = f32(b-360)
        delta = f32(b-a)
        speed = f32(f32(speed + f32(delta*gain))*damp)
        if max(abs(delta), abs(speed)) < f32(.01):
            angle, speed = target, 0.
        elif angle < 0:
            angle = f32(angle+360)
        elif angle >= 360:
            angle = f32(angle-360)
        put(m, ACTOR+132, bits(speed))
    put(m, ACTOR, bits(angle))
    return m, calls


class SpringGuest(FactoryOracle):
    def record_call(self, target):
        if target == ENTRY:
            assert self.r[4] == ACTOR
            return
        assert target in (ANGLE, BOUNCE)
        args = (self.f[12], self.f[14]) if target == ANGLE else (self.r[4],)
        self.calls.append((target, args))

    def hook(self, target):
        assert target == BOUNCE
        bounce(self.memory, self.case)
        for i in range(4):
            self.put(self.r[29]+4*i, 0xabab0000+i, 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xcdcd0000+i
        self.f[:20] = [0xbad00000]*20

    def execute(self, w):
        if w >> 21 == 0x230 and w & 63 in (4, 5):
            v = self.f[w >> 11 & 31]
            self.f[w >> 6 & 31] = bits(math.sqrt(flt(v))) if w & 63 == 4 else v & 0x7fffffff
            return
        return super().execute(w)


class DistanceSpringTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.rom = (cls.conker/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>172I', cls.rom, 0x118ac4))

    def test_dispatch_and_state(self):
        visited = set()
        for c in cases():
            start = 0x15113ee0 if not c.phase else 0x15113fb8
            stop = start+16
            window = struct.unpack_from('>4I', self.rom, start-0x15000000+0x2d4b0)
            connected = {ENTRY+4*i: w for i, w in enumerate(self.code)}
            connected.update({ANGLE+4*i: w for i, w in enumerate(
                struct.unpack_from('>24I', self.rom, 0x75f20))})
            connected[stop] = 0
            guest = SpringGuest(window, fixture(c), c, entry=start, s={}, arguments=(0,),
                                connected=connected)
            guest.r[16] = ACTOR
            guest.code = WindowCode(guest.code, guest)
            guest.code.ends = (stop,)
            want, calls = expected(guest.memory, c)
            before, fp = guest.r[:], guest.f[:]
            with self.assertRaises(WindowBoundary):
                guest.run()
            visited.update(guest.visits)
            self.assertEqual(guest.calls, calls, c)
            self.assertEqual(guest.r[16:24]+guest.r[28:31], before[16:24]+before[28:31], c)
            self.assertEqual(guest.r[31], stop)
            self.assertEqual(guest.f[20:], fp[20:], c)
            for m in (want, guest.memory):
                for address in range(STACK+c.phase-64, STACK+c.phase+4):
                    m.pop(address, None)
            self.assertEqual(guest.memory, want, c)
        # Three duplicate instructions follow unconditional branches. Their
        # other predecessors use branch-likely delay slots and skip the copies.
        self.assertEqual([i for i in range(172) if ENTRY+4*i not in visited], [130, 140, 150])

    def test_retail_slot_and_registration(self):
        elf = (self.conker/'build/conker.us.elf').read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols['func_150EB614'], ENTRY)
        self.assertEqual(struct.unpack_from('>III', self.rom, 0x22d750+44*12), (ENTRY, 0, 0))
        for address, offset, size in [(0x80088c90, 0x22d750, 1072), (PARAMS, 0x245f9c, 12)]:
            pos = elf_slot_offset(elf, address, size)
            self.assertEqual(elf[pos:pos+size], self.rom[offset:offset+size])
        for address, count in [(ENTRY, 172), (ANGLE, 24), (BOUNCE, 10),
                               (0x1509e900, 285), (0x15113e54, 127)]:
            pos = elf_slot_offset(elf, address, count*4)
            off = address-0x15000000+0x2d4b0
            self.assertEqual(elf[pos:pos+count*4], self.rom[off:off+count*4])
        blob, refs = payload(self.conker/'build/src/game/generated_1188E0.c.o', 'func_150EB614')
        self.assertEqual((len(blob), len(refs)), (688, 12))
        self.assertEqual(bound_blob(blob, refs, symbols), self.code)
        with (self.conker/'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_150EB614' for r in csv.DictReader(f)))

    def test_native_state_changes(self):
        rows = []
        for c in cases():
            if c.phase:
                continue
            m, calls = expected(fixture(c), c)
            args = calls[0][1] if calls and calls[0][0] == ANGLE else (0, 0)
            values = [c.state, c.track, c.switch, c.move, c.dt, *c.xyz, bits(c.angle),
                      bits(c.speed), int(bool(calls) and c.state < 2), *args,
                      read(m, ACTOR), m[ACTOR+115], read(m, ACTOR+60),
                      *(read(m, ACTOR+i) for i in (124, 128, 132))]
            rows.append('{' + ','.join(map(str, values)) + '}')
        source = (self.conker/'src/game/generated_1188E0.c').read_text()
        self.fixture = source[:source.index('/* Recovered record')] + source[
            source.index('f32 fabsf(f32);'):source.index('\n}\n', source.index('void func_150EB614('))+3] + r'''
static const u32 vectors[][19] = {
''' + ',\n'.join(rows) + r'''
};
static union { u32 align; u8 bytes[160]; } space;
static struct126 model;
struct127 D_800CC2D0[26];
s32 D_800BE9E4;
f32 D_800A14DC = .3f, D_800A14E0 = 8.f / 740.f, D_800A14E4 = .01f;
static const u32 *v;
static int error, calls, moves;
static u32 raw(f32 f) { union { f32 f; u32 u; } x = {f}; return x.u; }
static f32 value(u32 u) { union { u32 u; f32 f; } x = {u}; return x.f; }
f32 fabsf(f32 f) { return value(raw(f) & 0x7fffffff); }
f32 sqrtf(f32 f) { __asm__("sqrtss %1, %0" : "=x"(f) : "x"(f)); return f; }
f32 func_15048A70(f32 a, f32 b) {
    calls++;
    if (raw(a) != v[11] || raw(b) != v[12]) error = 1;
    if (a-b > 180) a -= 360;
    else if (a-b <= -180) b -= 360;
    return b-a;
}
void func_15117770(u8 *p) {
    moves++;
    if (p != space.bytes) error = 2;
    p[115] ^= 0x40;
    if (v[3]) *(f32 *)p = 9.5f;
}
'''
        self.run_host(r'''
u32 i, j;
u8 *p = space.bytes;
D_800CC2D0[0].x_position = 1;
D_800CC2D0[0].y_position = 2;
D_800CC2D0[0].z_position = 3;
for (i = 0; i < sizeof(vectors)/sizeof(*vectors); ++i) {
    v = vectors[i];
    error = calls = moves = 0;
    p[115] = 0xb4 | v[0];
    p[79] = 0xc2 | v[1]*4;
    D_800CC2D0[0].unk31C = v[1] && v[0] < 2 ? &model : 0;
    model.unk57 = v[2];
    D_800BE9E4 = (s32)v[4];
    for (j = 0; j < 3; j++) *(s16 *)(p+16+j*2) = v[5+j];
    *(f32 *)p = value(v[8]);
    *(u32 *)(p+60) = 123;
    *(f32 *)(p+124) = .75f;
    *(f32 *)(p+128) = .125f;
    *(f32 *)(p+132) = value(v[9]);
    func_150EB614(p);
    if (error) return error;
    if ((u32)calls != v[10] || moves != (v[0] == 2)) return 3;
    if (raw(*(f32 *)p) != v[13] || p[115] != v[14] || *(u32 *)(p+60) != v[15]) return 4;
    for (j = 0; j < 3; j++) if (raw(*(f32 *)(p+124+j*4)) != v[16+j]) return 5;
}
''')


if __name__ == '__main__':
    unittest.main()
