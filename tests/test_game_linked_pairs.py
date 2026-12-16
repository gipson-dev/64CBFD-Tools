"""Exercise the linked pair emitter directly and through both record tables."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_point_transform_match import put

RECORD, OWNER, CENTER = 0x30000, 0x50000, 0x60000
ENTRY, DISPATCH, GATE, FREE = 0x150F4DEC, 0x15149264, 0x150F51BC, 0x1516972C
DRAW, RANDOM, POSITION, PROJECT, EMIT = 0x150ADA68, 0x150ADA20, 0x15144B34, 0x15143874, 0x150F4570
TABLE, LATCH, STEP = 0x80088B20, 0x80088B40, 0x800BE9A4
ARITY = {ENTRY: 1, GATE: 0, FREE: 1, DRAW: 0, RANDOM: 0, POSITION: 1, PROJECT: 4, EMIT: 10}
OFFSET = (3., -7., 11.)
SAMPLES = (.25, .75, .5, .125, .625, .875)


def single(value):
    return floating(bits(value))


class PairMachine(FactoryOracle):
    def record_call(self, target):
        args = tuple(self.arguments(ARITY[target]))
        self.calls.append((target, args))
        if target == PROJECT:
            self.events_seen.append((target, *args[:2]))
        elif target == EMIT:
            xyz = tuple(struct.unpack('>3f', data(self.memory, p, 12)) for p in args[:2])
            self.events_seen.append((target, *xyz, *args[2:]))
        else:
            self.events_seen.append((target, *args))

    def hook(self, target):
        args = self.calls[-1][1]
        result = 0
        sample = 0.
        if target == DRAW:
            sample = next(self.samples)
            if sample == .875 and self.mutate:
                put(self.memory, self.identifier, 0xABED, 2)
                put(self.memory, self.scale, bits(2.5))
        elif target == RANDOM:
            result = next(self.random)
        elif target == POSITION:
            result = CENTER
        elif target == PROJECT:
            put(self.memory, args[2], args[1])
            put(self.memory, args[3], bits(float((args[0] ^ 0x80000000)-0x80000000)))
        elif target == EMIT and self.mutate:
            put(self.memory, RECORD+44, bits(1.25))
        else:
            assert target in (EMIT, FREE)
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.r[2] = result
        self.f[:20] = [0xA6000000+i for i in range(20)]
        self.f[0] = bits(sample)


class LinkedPairTests(unittest.TestCase):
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

        cls.body = game(ENTRY, 237)
        cls.parent = game(DISPATCH, 45)
        cls.gate = game(GATE, 11)
        cls.globals = {}
        for addr, off, size in ((TABLE, 0x22D5E0, 32), (0x8008A640, 0x22F100, 4),
                                (0x800A19F0, 0x2464B0, 0x74), (0x800A1A98, 0x246558, 20)):
            cls.globals.update({addr+i: v for i, v in enumerate(original(addr, off, size))})
        cls.rate, cls.delta, cls.turn, radius, cls.factor = struct.unpack('>5f', data(cls.globals, 0x800A1A98, 20))
        if radius != 381.:
            raise AssertionError(radius)

    def check(self, value, gate, row, swap, link=0, mutate=False):
        mem = {STACK+i: i & 255 for i in range(-1024, 128)}
        mem.update(self.globals)
        mem.update({RECORD+i: 0 for i in range(64)})
        mem[LATCH] = int(gate == 1)
        put(mem, STEP, bits(0. if value == 1. else 1.))
        put(mem, RECORD+40, OWNER)
        put(mem, RECORD+44, bits(value))
        mem[RECORD+48], mem[RECORD+49] = 255 if gate == -1 else 0, row
        mem[RECORD+1], mem[RECORD+12] = 0x83, 0xC5
        mem[RECORD+16], mem[RECORD+17] = (96, 255) if link == 1 else (255, 86)
        put(mem, RECORD+14, 65535 if link == 1 else 1, 2)
        mem[OWNER+0x23D] = 0x94
        heading = -397.25 if row else 245.5
        put(mem, OWNER+0x380, bits(heading))
        for i, x in enumerate(OFFSET):
            put(mem, CENTER+4*i, bits(x))
        count, ids, scales = struct.unpack('>B3xII', data(mem, TABLE+12*row, 12))
        self.assertEqual(count, (3, 16)[row])
        choice = 0xFFFFFFFE % count
        ident, scale = ids+choice*2, scales+choice*4
        code = {GATE+i*4: word for i, word in enumerate(self.gate)}
        if link:
            code.update({ENTRY+i*4: word for i, word in enumerate(self.body)})
        want = dict(mem)
        vm = PairMachine(self.parent if link else self.body, mem, entry=DISPATCH if link else ENTRY,
                         arguments=(RECORD,), connected=code)
        vm.events_seen = []
        vm.samples = iter((.5,) + SAMPLES*4)
        vm.random = iter((swap, 0xFFFFFFFE)*4)
        vm.mutate, vm.identifier, vm.scale = mutate, ident, scale
        vm.run()
        events = [(ENTRY, RECORD)] if link else []
        if gate != -1:
            events.append((GATE,))
            want[LATCH] = 0
        if gate:
            events.append((DRAW,))
            if value != 1.:
                value = single(value + single(self.rate + single(.5*self.delta)))
            angle = int(single((heading+180)*self.turn))
            if value > 1.:
                events.append((POSITION, 0x94))
            while value > 1.:
                ends = []
                for i, a in enumerate((angle+21, angle-21)):
                    r = SAMPLES[2*i]*381 + 254
                    events.extend([(DRAW,), (PROJECT, a & 0xFFFFFFFF, bits(r)), (DRAW,)])
                    ends.append((r+3, SAMPLES[2*i+1]*212-140, a+11))
                if swap & 1:
                    ends.reverse()
                events.extend([(RANDOM,), (RANDOM,), (DRAW,), (DRAW,)])
                if mutate:
                    put(want, ident, 0xABED, 2)
                    put(want, scale, bits(2.5))
                    value = 1.25
                gain, = struct.unpack('>f', data(want, scale, 4))
                result = single(gain*single(self.factor+single(.875*self.factor)))
                events.append((EMIT, *ends, want[ident+1], bits(11.25), bits(1/11.25), bits(result), 0, 0, 0xC5, 0x83))
                value = single(value-1)
            put(want, RECORD+44, bits(value))
        if link == 1:
            events.append((FREE, RECORD))
        self.assertEqual(vm.events_seen, events)
        self.assertEqual(public(vm.memory), public(want))

    def test_pairs(self):
        for value in (0., .99, 1., 2.75):
            for gate in (-1, 0, 1):
                for row in range(2):
                    for swap in (2, 3):
                        self.check(value, gate, row, swap)

    def test_record_dispatch(self):
        for link in (1, 2):
            for gate in (-1, 0, 1):
                for row in range(2):
                    for swap in (0, 1):
                        self.check(2.75, gate, row, swap, link, True)

    def test_native(self):
        src = (self.conker/'src/game/generated_121A20.c').read_text()
        payload = src[src.rindex('typedef struct {', 0, src.index('} Func150F4D5CPayload;')):
                      src.index('} Func150F4D5CPayload;')+len('} Func150F4D5CPayload;')]
        emit = src[src.index('void func_150F4570('):src.index(' {', src.index('void func_150F4570('))]
        body = src[src.rindex('typedef struct {', 0, src.index('} LinkedResources4DEC;')):]
        self.fixture = ('#include <ultra64.h>\n#include "functions.h"\nextern f32 D_800BE9A4;\nf32 *func_15144B34(s32);\n'
                        + emit + ';\n' + payload + '\n' + body + DRIVER)
        self.run_host(CASES)


DRIVER = r'''
static struct {
    u8 header[40];
    Func150F4D5CPayload payload;
} record;
static f32 owner[256], center[] = {3, -7, 11};
static u16 ids[16];
static f32 scales[16];
static int permit, calls, samples, swaps, flip, error, selected;
f32 D_800A1A98 = .125f, D_800A1A9C = .25f, D_800A1AA0 = .5f;
f32 D_800A1AA8 = .125f, D_800BE9A4 = 1;
LinkedResources4DEC D_80088B20[] = {{3, {0}, ids, scales}, {16, {0}, ids, scales}};
static s32 gate(void) { calls++; return permit; }
s32 (*D_80088B38[])(void) = {gate};
f32 *func_15144B34(s32 index) {
    if (index != 0x94) error = 1;
    return center;
}
s32 func_150ADA20(void) { return swaps++ ? -2 : flip; }
f32 func_150ADA68(void) {
    static const f32 values[] = {.5f,.25f,.75f,.5f,.125f,.625f,.875f};
    if (samples == 6) {
        ids[selected] = 0xABED;
        scales[selected] = 2;
    }
    if (samples >= 7) { error = 2; return 0; }
    return values[samples++];
}
void func_15143874(s16 a, f32 r, f32 *x, f32 *z) { *x = r; *z = a; }
void func_150F4570(f32 *a, f32 *b, u8 id, f32 duration, f32 inverse, f32 scale,
                  u8 enabled, s32 lifetime, u8 slot, s32 context) {
    f32 *first = flip ? b : a, *second = flip ? a : b;
    if (first[0] != 352.25f || first[1] != 19 || first[2] != 132 ||
        second[0] != 447.5f || second[1] != -113.5f || second[2] != 90 ||
        id != 0xED || duration != 11.25f || inverse != 1.0f/11.25f ||
        scale != .46875f || enabled || lifetime || slot != 197 || context != 131) error = 3;
    record.payload.value = 1.25f;
}
'''

CASES = r'''
int row, selector, active;
void (*callback)(struct260 *) = func_150F4DEC;
record.payload.owner = (u8 *)owner;
record.payload.owner[0x23D] = 0x94;
owner[0x380/4] = 20;
record.header[1] = 131;
record.header[12] = 197;
for (selector=-1; selector<=0; selector++) for (permit=0; permit<2; permit++)
for (row=0; row<2; row++) for (flip=0; flip<2; flip++) {
    samples = swaps = calls = error = 0;
    record.payload.selector = selector;
    record.payload.variant = row;
    record.payload.value = 2.75f;
    selected = row ? 14 : 2;
    ids[selected] = 0;
    scales[selected] = 0;
    callback((struct260 *)&record);
    active = selector || permit;
    if (calls != (selector == 0) || samples != active*7 || swaps != active*2 || error) return 10+error;
    if (record.payload.value != (active ? .25f : 2.75f)) return 14;
}
'''
