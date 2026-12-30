"""Verify the three local point emitters against the game image and compiled C."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_point_transform_match import put

OWNER, MATRIX, CREATED = 0x30000, 0x50000, 0x70000
ENTRY, CALLER, COPY = 0x150FA520, 0x15071998, 0x10022EC0
TRANSFORM, HEIGHT, TRAIL, BURST = 0x15143134, 0x1504715C, 0x15153F18, 0x15150178
SAMPLE, RANDOM, CREATE, NOTIFY = 0x150ADA68, 0x150ADA20, 0x15130280, 0x151C329C
OWNER_PTR, ORIGIN, POINTS, VALUES = 0x800D154C, 0x800A5480, 0x800A1CFC, 0x800A1D98
NEG = 0xFFFFFFFF


class PointMachine(FactoryOracle):
    def execute(self, word):
        # IDO converts the bounded intensity to an unsigned byte via round-to-zero.
        if word >> 21 == 0x222:
            assert (word >> 11 & 31) == 31
            self.r[word >> 16 & 31] = self.control
        elif word >> 21 == 0x226:
            assert (word >> 11 & 31) == 31
            self.control = self.r[word >> 16 & 31]
        elif word >> 21 == 0x230 and word & 63 == 36:
            v, = struct.unpack('>f', struct.pack('>I', self.f[word >> 11 & 31]))
            assert self.control == 1 and 100 <= v <= 200
            self.f[word >> 6 & 31] = int(v)
        else:
            super().execute(word)

    def record_call(self, target):
        counts = {ENTRY: 4, COPY: 3, TRANSFORM: 3, HEIGHT: 2, TRAIL: 5, BURST: 5,
                  SAMPLE: 0, RANDOM: 0, CREATE: 6, NOTIFY: 3}
        args = tuple(x & NEG for x in self.arguments(counts[target]))
        self.calls.append((target, args))

    def hook(self, target):
        args = self.calls[-1][1]
        result = 0
        if target == TRANSFORM:
            for i, value in enumerate(self.point):
                self.memory[args[1]+i] = value
        elif target == HEIGHT:
            put(self.memory, args[0], bits(-1.5))
        elif target in (TRAIL, BURST):
            self.packets.append(data(self.memory, args[0], 76 if target == TRAIL else 72))
            assert data(self.memory, args[2], 4) == struct.pack('>f', -1.5)
            put(self.memory, args[1], 0xBAD00BAD)
        elif target == RANDOM:
            result = next(self.flips)
        elif target == CREATE:
            self.effect = data(self.memory, args[0], 112)
            result = CREATED if self.allocate else 0
        elif target == NOTIFY:
            assert data(self.memory, args[0], 12) == self.point
        else:
            assert target == SAMPLE
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.r[2] = result
        self.f[:20] = [0xA6000000+i for i in range(20)]
        if target == SAMPLE:
            self.f[0] = bits(next(self.samples))


class PointEmitterTests(unittest.TestCase):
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

        cls.body = struct.unpack('>328I', original(ENTRY, 0x1279D0, 1312))
        cls.parents = [struct.unpack('>13I', original(CALLER+i, 0x9EE48+i, 52))
                       for i in range(0, 156, 52)]
        cls.copy = struct.unpack('>11I', original(COPY, 0x22EC0, 44))
        cls.globals = {}
        for addr, off, size in ((ORIGIN, 0x249F40, 12), (POINTS, 0x2467BC, 36), (VALUES, 0x246858, 32)):
            cls.globals.update({addr+i: x for i, x in enumerate(original(addr, off, size))})

    def check(self, index, flips, link, allocate, active=True):
        channel, context = (255, 1) if link else (0xA3, 0xABCD0021)
        home = STACK-376-(24 if link else 0)
        mem = {STACK+i: (i*17+flips*31+index) & 255 for i in range(-1024, 128)}
        mem.update(self.globals)
        mem.update({CREATED+i: 0xA5 for i in range(256)})
        put(mem, OWNER_PTR, OWNER)
        put(mem, OWNER+0x1D4, MATRIX if active else 0)
        want = dict(mem)
        code = {COPY+4*i: w for i, w in enumerate(self.copy)}
        if link:
            code.update({ENTRY+4*i: w for i, w in enumerate(self.body)})
        vm = PointMachine(self.parents[index] if link else self.body, mem,
                          entry=CALLER+52*index if link else ENTRY, connected=code,
                          arguments=(0xDD,) if link else (OWNER, index | 0xAB00, channel | 0xFF00, context))
        vm.control = 3
        vm.point = struct.pack('>fff', -2.25, index+0.5, 4.375)
        vm.allocate, vm.packets = allocate, []
        x, y = index/4, flips/8
        vm.samples = iter((x, y))
        vm.flips = iter((0x80000000 | (flips & 1), 0xF0 | (flips >> 1)))
        vm.run()
        self.assertEqual(vm.control, 3)
        calls = [(ENTRY, (OWNER, index, channel, context))] if link else []
        if active:
            point, height = home+0x16C, home+0x148
            calls.extend([(TRANSFORM, (POINTS+12*index, point, MATRIX+0x140)), (HEIGHT, (height, OWNER)),
                          (TRAIL, (home+0xFC, home+0x104, height, channel, context)),
                          (BURST, (home+0xB4, home+0xBC, height, channel, context)),
                          (SAMPLE, ()), (SAMPLE, ()), (RANDOM, ()), (RANDOM, ()),
                          (CREATE, (home+0x44, 1, 0, 20, channel, context))])
            intensity, duration = 100+y*100, 10+x*3
            self.check_packets(vm, want, home, flips, intensity)
            if allocate:
                calls.append((COPY, (CREATED+0xA8, home+0x30, 20)))
                state = struct.pack('>ff4sff', 0, duration, data(want, VALUES+28, 4),
                                    intensity, intensity/(duration*duration))
                for i, v in enumerate(state):
                    want[CREATED+0xA8+i] = v
            calls.append((NOTIFY, (point, channel, context)))
        self.assertEqual(vm.calls, calls)
        self.assertEqual(public(vm.memory), public(want))

    def check_packets(self, vm, mem, home, flips, intensity):
        values = struct.unpack('>8f', data(mem, VALUES, 32))
        trail = bytearray(data(mem, home+0xFC, 76))
        struct.pack_into('>4h12s6f8hB', trail, 0, 0, 255, -40, 50, vm.point,
                         4, *values[:3], 12, values[3], 9, 6, 3, 1, 30, 50, 100, 100, 1)
        struct.pack_into('>fhhI', trail, 64, 1, 16, 15, 0)
        burst = bytearray(data(mem, home+0xB4, 72))
        struct.pack_into('>4h12s2h2f2h2f2B', burst, 0, 0, 255, -63, 24, vm.point,
                         7, 6, 8, 10, 35, 11, *values[4:6], 100, 100)
        struct.pack_into('>ffBB', burst, 48, 123, 104, 1, 1)
        struct.pack_into('>fB', burst, 60, 1, 1)
        struct.pack_into('>f', burst, 68, values[6])
        self.assertEqual(vm.packets, [trail, burst])
        effect = bytearray(data(mem, home+0x44, 112))
        struct.pack_into('>IIHHII10B3H3f', effect, 0, 0x200005, 0, 0x4403, 300, 0, 0,
                         255, 255, 255, 255, 220, 220, 255, int(intensity), 255, 121,
                         1, 255, 1, 1, 0, 0)
        effect[48:84] = vm.point + data(mem, ORIGIN, 12)*2
        struct.pack_into('>fII7B', effect, 84, 0, 0x4C000 | (flips << 6), 0, 6, 6, 39, 255, 255, 0, 255)
        self.assertEqual(vm.effect, effect)

    def cases(self, link):
        for index in range(3):
            self.check(index, 0, link, False, False)
            for flips in range(4):
                for allocate in (True, False):
                    self.check(index, flips, link, allocate)

    def test_emitter(self):
        self.cases(False)

    def test_caller(self):
        self.cases(True)

    def test_native(self):
        source = (self.conker/'src/game/generated_126F60.c').read_text()
        start = source.rindex('typedef struct {', 0, source.index('} ParticleA520;'))
        body = source[start:source.index('\n}', source.index('void func_150FA520('))+2]
        self.fixture = r'''
#include <ultra64.h>
#include "structs.h"
#include "game/angular_trail.h"
void *memcpy(void *, const void *, u32);
s32 func_150ADA20(void);
struct17 D_800A5480;
''' + body + DRIVER
        self.run_host(CASES)


DRIVER = r'''
static struct127 owner;
static u8 matrix[512];
static struct { u8 header[0xA8]; ParticleStateA520 state; } particle;
static int choice, selected, allocate, error, step;
static HeightResult71820 *surface;
struct17 D_800A1CFC[3];
const f32 D_800A1D98=1, D_800A1D9C=2, D_800A1DA0=3, D_800A1DA4=4;
const f32 D_800A1DA8=5, D_800A1DAC=6, D_800A1DB0=7, D_800A1DB4=8;
void *memcpy(void *dst, const void *src, u32 size) {
    u8 *out=dst;
    const u8 *in=src;
    while (size--) *out++=*in++;
    return dst;
}
void func_15143134(f32 *in, f32 *out, u8 *transform) {
    struct17 *p=(struct17 *)out;
    if (++step!=1 || in!=(f32 *)&D_800A1CFC[selected] || transform!=matrix+0x140) error=11;
    p->unk0=selected; p->unk4=-4; p->unk8=3;
}
void func_1504715C(HeightResult71820 *h, HeightActor71820 *actor) {
    if (++step!=2 || actor!=(HeightActor71820 *)&owner) error=12;
    surface=h;
    h->height=6;
}
void func_15153F18(void *angles, void *settings, s32 h, u32 channel, s32 context) {
    TrailA520 *t=angles;
    if (++step!=3 || settings!=&t->point || h!=(s32)surface || channel!=231 || context!=-7 ||
        t->point.unk0!=selected || t->angles[2]!=-40 || t->radiusRange!=4 ||
        t->countBase!=9 || t->modeRange!=100 || t->second!=15 || t->request) error=13;
    t->point.unk0=-1;
}
void func_15150178(void *angles, void *settings, s32 h, u8 channel, s32 context) {
    BurstA520 *b=angles;
    if (++step!=4 || settings!=&b->point || h!=(s32)surface || channel!=231 || context!=-7 ||
        b->point.unk0!=selected || b->angles[3]!=24 || b->durationBase!=35 ||
        b->alphaRange!=100 || b->valueRange20!=6 || b->chance3C!=7) error=14;
    b->point.unk0=-2;
}
f32 func_150ADA68(void) {
    if (++step==5) return 0.5f;
    if (step!=6) error=15;
    return 0.125f;
}
s32 func_150ADA20(void) {
    if (++step==7) return choice & 1;
    if (step!=8) error=16;
    return choice >> 1;
}
void *func_15130280(void *arg, u8 n, void *p, s32 bytes, u8 channel, s32 context) {
    ParticleA520 *d=arg;
    if (++step!=9 || n!=1 || p || bytes!=20 || channel!=231 || context!=-7 ||
        d->flags!=0x200005 || d->renderFlags!=(0x4C000U | (choice<<6)) ||
        d->position.unk0!=selected || d->color1B!=112 || d->updateCallback!=39 ||
        d->lifetime!=300 || d->callback64!=-1 || d->callback66!=255) error=17;
    return allocate ? &particle : NULL;
}
void func_151C329C(struct17 *p, s32 channel, s32 context) {
    if (++step!=10 || p->unk0!=selected || p->unk4!=-4 || channel!=231 || context!=-7) error=18;
    if (particle.state.intensity!=(allocate ? 112.5f : -1)) error=19;
}
'''

CASES = r'''
int active;
if (sizeof(ParticleA520)!=112 || sizeof(ParticleStateA520)!=20 || sizeof(TrailA520)!=76 ||
    sizeof(BurstA520)!=72 || sizeof(HeightResult71820)!=36) return 10;
for (active=0; active<2; active++) for (selected=0; selected<3; selected++)
for (choice=0; choice<4; choice++) for (allocate=0; allocate<2; allocate++) {
    owner.unk1D4=active ? (void *)matrix : NULL;
    particle.state.intensity=-1;
    step=error=0;
    func_150FA520(&owner,selected,231,-7);
    if (error) return error;
    if (step!=10*active) return 20;
    if (active && allocate) {
        if (particle.state.age || particle.state.duration!=11.5f || particle.state.rate!=8 ||
            particle.state.decay!=112.5f/(11.5f*11.5f)) return 21;
    } else if (particle.state.intensity!=-1) return 22;
}
'''
