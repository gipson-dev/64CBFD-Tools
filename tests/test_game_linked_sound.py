"""Check the linked actor's intensity and positional sound through callback slot 7."""
import math
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_point_transform_match import put, read

ACTOR, LISTENER = 0x30000, 0x50000
ENTRY, PARENT, TABLE = 0x150F4A38, 0x151321D0, 0x80089914
ORIGIN, LENGTH = 0x15144B34, 0x15143E64
MOVE, RNG, START = 0x1000F9D4, 0x150ADA20, 0x10010F88
ARITY = {ENTRY: 1, ORIGIN: 1, LENGTH: 1, MOVE: 4, RNG: 0, START: 10}
POS = (-42.75, 300.25, -123.875)
MOVED = (9.625, -100.875, 80.25)
DISTANCES = (0., 199.75, 200., 200.25, 499.75, 500., 502.75, 640., 850., 1199.75, 1200., 1200.25)


def vector(mem, addr, xyz):
    for i, x in enumerate(xyz):
        put(mem, addr+4*i, bits(x))


class SoundMachine(FactoryOracle):
    def double(self, i):
        return struct.unpack('>d', struct.pack('>II', self.f[i+1], self.f[i]))[0]

    def store_double(self, i, value):
        self.f[i+1], self.f[i] = struct.unpack('>II', struct.pack('>d', value))

    def execute(self, word):
        op, fmt, ft, fs, fd, fn = word >> 26, word >> 21 & 31, word >> 16 & 31, word >> 11 & 31, word >> 6 & 31, word & 63
        if op == 17 and fmt in (2, 6):
            AreaOracle.execute(self, word)
        elif op == 17 and fmt == 16 and fn == 4:
            self.f[fd] = bits(math.sqrt(floating(self.f[fs])))
        elif op == 17 and fmt == 16 and fn == 33:
            self.store_double(fd, floating(self.f[fs]))
        elif op == 17 and fmt == 17 and fn == 2:
            self.store_double(fd, self.double(fs) * self.double(ft))
        elif op == 17 and fmt == 17 and fn == 36:
            # The two bounds on distance limit this conversion to [0, 255).
            value = self.double(fs)
            assert self.fcsr & 3 == 1 and 0 <= value < 255
            self.f[fd] = int(value)
        else:
            super().execute(word)

    def record_call(self, target):
        args = tuple(self.arguments(ARITY[target]))
        self.calls.append((target, args))
        if target == LENGTH:
            assert data(self.memory, args[0], 12) == struct.pack('>3f', self.distance, 0., 0.)
        assert self.fcsr == 0x80

    def hook(self, target):
        result = 0
        if target == RNG:
            result = 0xFFFFAAAA
            if self.mutate:
                put(self.memory, ACTOR+0x88, 0x5678)
                vector(self.memory, ACTOR+0x38, MOVED)
        elif target == START:
            result = 0xABCD
            if self.mutate:
                put(self.memory, ACTOR+0x88, 0x1000BEEF)
        else:
            assert target == MOVE
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xBB000000+i)
        for reg in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[reg] = 0xA5000000+reg
        self.r[2] = result
        self.f[:20] = [0xA6000000+i for i in range(20)]


class LinkedSoundTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, size):
            start = elf_slot_offset(elf, addr, size)
            raw = elf[start:start+size]
            if raw != rom[off:off+size]:
                raise AssertionError(hex(addr))
            return raw

        def game(addr, words):
            return struct.unpack('>%dI' % words, original(addr, addr-0x15000000+0x2D4B0, words*4))

        cls.body = game(ENTRY, 177)
        cls.parent = game(PARENT, 119)
        cls.helpers = {}
        for address, size in ((ORIGIN, 13), (LENGTH, 12)):
            cls.helpers.update({address+i*4: w for i, w in enumerate(game(address, size))})
        cls.table = original(TABLE, 0x22E3D4, 32)
        cls.constants = original(0x800A1A88, 0x246548, 16)
        if struct.unpack('>dd', cls.constants) != (1/700, 255.):
            raise AssertionError('intensity constants')

    def check(self, flags, distance, active, linked=False, mutate=False):
        mem = {STACK+i: (i*17+flags) & 255 for i in range(-1024, 128)}
        mem.update({ACTOR+i: 0xCD for i in range(512)})
        mem.update({TABLE+i: v for i, v in enumerate(self.table)})
        mem.update({0x800A1A88+i: v for i, v in enumerate(self.constants)})
        vector(mem, ACTOR+0x38, POS)
        put(mem, 0x800DBFF0, LISTENER)
        vector(mem, LISTENER+0x2F8, (POS[0]-distance, POS[1], POS[2]))
        put(mem, ACTOR+0x60, 0x280000)
        mem[ACTOR+0x71], mem[ACTOR+0x72] = 0, 7
        mem[ACTOR+0x194] = flags
        put(mem, ACTOR+0x88, 0xFEDC1234 if active else 0x1234)
        code = dict(self.helpers)
        want, calls = dict(mem), []
        if linked:
            code.update({ENTRY+4*i: v for i, v in enumerate(self.body)})
            put(want, ACTOR+0x60, 0x80000)
            calls.append((ENTRY, (ACTOR,)))
        vm = SoundMachine(self.parent if linked else self.body, mem, entry=PARENT if linked else ENTRY,
                          arguments=(ACTOR,), connected=code)
        vm.distance, vm.mutate, vm.fcsr = distance, mutate, 0x80
        vm.run()
        if flags & 3:
            home = STACK - (40 if linked else 0) - 96
            calls.extend([(ORIGIN, (0,)), (LENGTH, (home+0x48,))])
        if flags & 1:
            want[ACTOR+0x70] = min(255, max(0, int((distance-500.) * (1/700) * 255.)))
        if flags & 6 == 2:
            if active:
                calls.append((MOVE, (0xFEDC, 0xFFFFFFD6, 300, 0xFFFFFF85)))
            elif distance < 200:
                calls.append((RNG, ()))
                pos = MOVED if mutate else POS
                coords = tuple(int(v) & 0xFFFFFFFF for v in pos)
                calls.append((START, (0x5678 if mutate else 0x1234, 0x6AAA, 0, 0, 0xFFFFFFFF,
                                      *coords, 10000, 20000)))
                if mutate:
                    vector(want, ACTOR+0x38, MOVED)
                put(want, ACTOR+0x88, 0xBBCDBEEF if mutate else 0xABCD1234)
        self.assertEqual(vm.calls, calls)
        self.assertEqual(vm.fcsr, 0x80)
        self.assertEqual(vm.r[2], 1)
        self.assertEqual(public(vm.memory), public(want))

    def test_thresholds_and_flags(self):
        for flags in range(8):
            for distance in DISTANCES:
                for active in (False, True):
                    self.check(flags, distance, active)

    def test_actor_dispatch(self):
        self.assertEqual(struct.unpack_from('>I', self.table, 28)[0], ENTRY)
        for flags in range(8):
            for distance in (100., 850., 1200.):
                for active in (False, True):
                    self.check(flags | 0xF8, distance, active, linked=True, mutate=True)

    def test_native(self):
        src = (self.conker/'src/game/generated_121A20.c').read_text()
        motion = src[src.rindex('typedef struct {', 0, src.index('} LinkedMotion4570;')):
                     src.index('} LinkedMotion4570;')+len('} LinkedMotion4570;')]
        callback = src[src.index('extern f64 D_800A1A88'):src.index('void func_150F4CFC(')]
        self.fixture = '#include <ultra64.h>\n#include "functions.h"\n' + motion + '\n' + callback + DRIVER
        self.run_host(CASES)


DRIVER = r'''
typedef struct {
    LinkedActor4A38 actor;
    u8 retained[0xE4];
    LinkedMotion4570 motion;
} SoundFixture;
static SoundFixture sample;
static int calls, error;
static f32 origin[3], distance;
f64 D_800A1A88 = 1.0/700.0, D_800A1A90 = 255.0;

f32 *func_15144B34(s32 index) {
    if (index || calls) error = 1;
    calls = 1;
    return origin;
}
f32 func_15143E64(f32 *delta) {
    if (calls != 1 || delta[0] != distance || delta[1] || delta[2]) error = 2;
    calls = 2;
    return distance;
}
void func_1000F9D4(u16 id, s16 x, s16 y, s16 z) {
    if (calls != 2 || id != 0xFEDC || x != -42 || y != 300 || z != -123) error = 3;
    calls = 3;
}
s32 func_150ADA20(void) {
    if (calls != 2) error = 4;
    calls = 4;
    sample.actor.x = 9.625f;
    sample.actor.sound = 0x5678;
    return -21846;
}
u16 func_10010F88(s32 id, u16 pitch, s16 a, u8 b, s32 c, s16 x, s16 y, s16 z, s16 near, s16 far) {
    if (calls != 4 || id != 0x5678 || pitch != 0x6AAA || a || b || c != -1 ||
        x != 9 || y != 300 || z != -123 || near != 10000 || far != 20000) error = 5;
    calls = 5;
    sample.actor.sound = 0x1000BEEF;
    return 0xABCD;
}
'''

CASES = r'''
static const f32 distances[] = {0,199.75f,200,200.25f,499.75f,500,502.75f,640,850,1199.75f,1200,1200.25f};
static const u8 intensities[] = {0,0,0,0,0,0,1,51,127,254,255,255};
s32 (*callback)(u8 *) = func_150F4A38;
int flags, active, i, expected;
u32 packed;
if ((u8 *)&sample.motion.flags - (u8 *)&sample != 0x194 ||
    (u8 *)&sample.actor.sound - (u8 *)&sample != 0x88) return 1;
for (flags=0; flags<8; flags++) for (active=0; active<2; active++) for (i=0; i<12; i++) {
    calls = error = 0;
    distance = distances[i];
    sample.motion.flags = flags;
    sample.actor.intensity = 205;
    sample.actor.x = -42.75f;
    origin[0] = sample.actor.x-distance;
    origin[1] = sample.actor.y = 300.25f;
    origin[2] = sample.actor.z = -123.875f;
    packed = sample.actor.sound = active ? 0xFEDC1234U : 0x1234U;
    if (callback((u8 *)&sample) != 1 || error) return 2;
    expected = (flags & 3) ? 2 : 0;
    if ((flags & 6) == 2) {
        if (active) expected = 3;
        else if (distance < 200) {
            expected = 5;
            packed = 0xBBCDBEEFU;
        }
    }
    if (calls != expected || sample.actor.sound != packed) return 3;
    if (sample.actor.intensity != (flags & 1 ? intensities[i] : 205)) return 4;
}
'''
