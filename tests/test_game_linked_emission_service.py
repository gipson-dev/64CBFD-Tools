"""Linked emission, including the original caller and untouched stack bytes."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_frame_timing_oracle import bits, STACK, put, read
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, data, public

ENTRY, PARENT = 0x150F4570, 0x150FAAEC
NORMAL, FLOAT, INT = 0x15145128, 0x150ADA68, 0x150ADA20
COS, SIN, ALLOC, COPY, POINT = 0x15047C00, 0x15047D60, 0x1513264C, 0x10022EC0, 0x1514470C
ARITY = {NORMAL: 4, FLOAT: 0, INT: 0, COS: 0, SIN: 0, ALLOC: 7, COPY: 3, POINT: 2, ENTRY: 10}
FIRST, SECOND, OUTPUT, RECORD = 0x80000, 0x81000, 0x50000, 0x30000
DRAWS = (.25, .5, .75, .125, 0., .25, .5, .75, .875)
POS = (3., -1., 5.)


def vector(mem, address, values):
    for i, value in enumerate(values):
        put(mem, address + 4*i, bits(value))


class Emission(FactoryOracle):
    def execute(self, word):
        if word & 0xFFE0003F == 0x46000007:  # neg.s
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31] ^ 0x80000000
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append((target, tuple(self.arguments(ARITY[target]))))
        if target == ENTRY:
            self.draw = 0

    def hook(self, target):
        a = self.calls[-1][1]
        value, result = 0xA5000000, 0xDEADBEEF
        if target == NORMAL:
            assert data(self.memory, a[0], 12) == struct.pack('>3f', 0., 0., 0. if self.zero else 4.)
            vector(self.memory, a[1], (0., 0., 1.))
            put(self.memory, a[2], bits(4.))
            put(self.memory, a[3], bits(.25))
            value = int(not self.zero)
        elif target == FLOAT:
            result = bits(DRAWS[self.draw])
            self.draw += 1
        elif target == INT:
            value = self.sign
        elif target in (COS, SIN):
            assert self.f[12] == bits(.5)
            result = bits(.625 if target == COS else -.75)
        elif target == ALLOC:
            self.burst = data(self.memory, a[0], 124)
            value = OUTPUT if self.success else 0
        elif target == COPY:
            assert a == (OUTPUT+0x170, self.r[29]+0x3C, 40)
            for i, byte in enumerate(data(self.memory, a[1], a[2])):
                self.memory[a[0]+i] = byte
            value = a[0]
        else:
            assert target == POINT
            vector(self.memory, a[1], POS if a[0] == FIRST else (3., -1., 9.))
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xA5000000+i)
        for reg in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[reg] = 0xAB000000+reg
        self.f[:20] = [0xAC000000+i for i in range(20)]
        self.r[2], self.f[0] = value, result


class LinkedEmissionTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, words):
            start = elf_slot_offset(elf, addr, 4*words)
            body = elf[start:start+4*words]
            if body != rom[off:off+4*words]:
                raise AssertionError(hex(addr))
            return list(struct.unpack('>%dI' % words, body))

        cls.body = original(ENTRY, 0x121A20, 216)
        cls.parent = original(PARENT, 0x127F9C, 126)

    def check(self, pattern, connected=False):
        zero, success = bool(pattern & 1), bool(pattern & 2)
        enabled, lifetime, sign = (255 if pattern & 4 else 0), (0xFFFFFFF9 if pattern & 8 else 0), pattern >> 4
        mem = {STACK+i: (17*i+pattern) & 255 for i in range(-2048, 1024)}
        mem.update({OUTPUT+i: 0xCD for i in range(512)})
        vector(mem, FIRST, POS)
        vector(mem, SECOND, POS if zero else (3., -1., 9.))
        vector(mem, 0x800A1A64, (8., 2., .5, 4., 2., -1., 4., -2.))
        args = (FIRST, SECOND, 254, bits(-2.), bits(.25), bits(.5), enabled, lifetime, 253, 0x81234567)
        if connected:
            put(mem, RECORD+0x28, FIRST)
            put(mem, RECORD+0x2C, SECOND)
            put(mem, RECORD+0x30, bits(1.5))
            mem[RECORD+1], mem[RECORD+12] = 253, 254
            mem[0x80088B2C] = 1
            put(mem, 0x80088B30, 0x60000)
            put(mem, 0x80088B34, 0x61000)
            mem[0x60000], mem[0x60001] = 0, 254
            put(mem, 0x61000, bits(.5))
            vector(mem, 0x800A1DB8, (.125, .25))
            put(mem, 0x800BE9A4, 0)
            code = {ENTRY+4*i: word for i, word in enumerate(self.body)}
            vm = Emission(self.parent, mem, entry=PARENT, arguments=(RECORD,), connected=code)
        else:
            vm = Emission(self.body, mem, entry=ENTRY, arguments=args)
        vm.zero, vm.success, vm.sign, vm.draw = zero, success, sign, 0
        before = vm.r[:]
        want = dict(mem)
        vm.run()
        self.assertEqual(vm.r[16:24]+vm.r[28:], before[16:24]+before[28:])
        calls = [t for t, _ in vm.calls]
        if connected:
            self.assertEqual(calls[:calls.index(ENTRY)+1], [FLOAT, POINT, POINT, INT, FLOAT, FLOAT, INT, ENTRY])
            self.assertEqual(read(vm.memory, RECORD+0x30), bits(.5))
            calls = calls[calls.index(ENTRY)+1:]
        expected = [NORMAL]
        if not zero:
            expected += [FLOAT, FLOAT, INT, FLOAT, FLOAT, COS, SIN] + [FLOAT]*5 + [ALLOC]
            if success:
                expected.append(COPY)
        self.assertEqual(calls, expected)
        if connected:
            self.assertEqual(vm.burst[0x56:0x58], b'\x00\xfe')
            return
        sp = STACK-256
        if not zero:
            burst = bytearray(data(want, sp+132, 124))
            struct.pack_into('>20fIhHB', burst, 0, 1., 1., .5, .5, 0., 90., 180., 1., 1., 1.,
                             *POS, -0., -0., -2., .5, 0., 1.5, 0., 0x14900, 300, 254, 8)
            struct.pack_into('>I11B', burst, 92, 0, 255, 22, 7, 0, 0, 0, 0, 0, 2, 255, 2)
            struct.pack_into('>IB', burst, 108, 0, 0)
            struct.pack_into('>hh', burst, 114, 1, 255)
            struct.pack_into('>I', burst, 120, lifetime)
            self.assertEqual(vm.burst, bytes(burst))
            self.assertIn((ALLOC, (sp+132, 3, 255, 0, 40, 253, 0x81234567)), vm.calls)
            if success:
                flags = int(bool(enabled)) + 2*bool(lifetime)
                motion = struct.pack('>9fB', 1., *POS, 2., -1.5 if sign else 1.5, .625, -.75, 28.75, flags)
                tail = data(want, sp+97, 3)
                want.update({OUTPUT+0x170+i: b for i, b in enumerate(motion+tail)})
        self.assertEqual(public(vm.memory), public(want))

    def test_paths(self):
        for pattern in range(32):
            self.check(pattern)

    def test_linked_caller(self):
        self.check(2, True)

    def test_native_layout(self):
        src = (self.conker/'src/game/generated_121A20.c').read_text()
        start = src.rindex('typedef struct {', 0, src.index('} LinkedMotion4570;'))
        body = src[start:src.index('typedef struct { f32 timer, x, y, z, phase')]
        self.fixture = '#include <ultra64.h>\n#include "functions.h"\nvoid *memcpy(void *, const void *, size_t);\n' + body + DRIVER
        self.run_host(CASES)


DRIVER = r'''
static int count, pattern, calls, fail;
static u8 output[512];
static f32 draws[] = {.25f,.5f,.75f,.125f,0,.25f,.5f,.75f,.875f};
f32 D_800A1A64=8, D_800A1A68=2, D_800A1A6C=.5f, D_800A1A70=4;
f32 D_800A1A74=2, D_800A1A78=-1, D_800A1A7C=4, D_800A1A80=-2;
void *memcpy(void *d, const void *s, size_t n) {
    u8 *p=d; const u8 *q=s;
    while (n--) *p++=*q++;
    return d;
}
s32 func_15145128(struct17 *d, struct17 *unit, f32 *len, f32 *inv) {
    if (d->unk0 || d->unk4 || d->unk8 != (pattern&1 ? 0 : 4)) fail=1;
    unit->unk0=unit->unk4=0; unit->unk8=1; *len=4; *inv=.25f;
    return !(pattern&1);
}
s32 func_150ADA20(void) { if (count!=2) fail=2; return pattern>>4; }
f32 func_150ADA68(void) { return draws[count++%9]; }
f32 cosf(f32 a) { if (a!=.5f || count!=4) fail=3; return .625f; }
f32 sinf(f32 a) { if (a!=.5f || count!=4) fail=4; return -.75f; }
void *func_1513264C(u8 *src, s32 kind, s32 id, struct ExtendedState15F680 *parent,
                    s32 size, u8 slot, s32 context) {
    LinkedBurst4570 *b=(LinkedBurst4570 *)src;
    if (kind!=3 || id!=255 || parent || size!=40 || slot!=253 || context!=-5 ||
        b->flags!=0x14900 || b->resource!=254 || b->position.unk4!=-1 ||
        b->velocity.unk8!=-2 || b->rotation.unk8!=180 || b->acceleration.unk8!=1.5f ||
        b->field78!=(pattern&8 ? -7 : 0) || b->lifetime!=300 || b->color[1]!=22) fail=5;
    calls++;
    return pattern&2 ? output : NULL;
}
'''

CASES = r'''
f32 a[3]={3,-1,5}, b[3]={3,-1,9};
LinkedMotion4570 m;
int i;
if (sizeof(m)!=40 || sizeof(LinkedBurst4570)!=124) return 1;
for (pattern=0; pattern<32; pattern++) {
    count=calls=fail=0;
    for (i=0;i<512;i++) output[i]=0xCD;
    func_150F4570(a, pattern&1 ? a : b, 254, -2, .25f, .5f, pattern&4 ? 255 : 0,
                  pattern&8 ? -7 : 0, 253, -5);
    if (fail || calls!=!(pattern&1) || count!=9*calls) return 2;
    for (i=0;i<512;i++)
        if (((pattern&3)!=2 || i<0x170 || i>=0x198) && output[i]!=0xCD) return 3;
    if ((pattern&3)==2) {
        memcpy(&m,output+0x170,sizeof(m));
        if (m.timer!=1 || m.start.unk8!=5 || m.angle!=2 || m.rate!=(pattern&16 ? -1.5f : 1.5f) ||
            m.cosine!=.625f || m.sine!=-.75f || m.radius!=28.75f || m.flags!=((pattern>>2)&3))
            return 4;
    }
}
'''
