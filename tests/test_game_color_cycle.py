"""Color-cycle callback, live dispatcher and three phase updates."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode

ENTRY, WINDOW, END = 0x150D2450, 0x15149290, 0x151492BC
TABLE, TAU, DELTA = 0x8008A4E8, 0x800A56A4, 0x800BE9A4
SIN, COLOR, WRAP = 0x15047D60, 0x1515D4D4, 0x15144B68
RECORD = 0x30000


def single(x):
    return floating(bits(x))


class CycleMachine(FactoryOracle):
    csr = 0x04

    def execute(self, word):
        # IDO temporarily selects truncation and checks the invalid flag
        # before trying the upper half of the unsigned range.
        fmt, ft, fs, fd = word >> 21 & 31, word >> 16 & 31, word >> 11 & 31, word >> 6 & 31
        if word >> 26 == 17 and fmt in (2, 6) and fs == 31:
            if fmt == 2:
                self.r[ft] = self.csr
            else:
                self.csr = self.r[ft]
        elif word >> 26 == 17 and fmt == 16 and word & 63 == 36:
            assert self.csr == 1
            value = floating(self.f[fs])
            if -(2**31) <= int(value) < 2**31:
                self.f[fd] = int(value) & 0xFFFFFFFF
                if value != int(value):
                    self.csr |= 4
            else:
                self.csr |= 0x40
                self.f[fd] = 0x80000000
        else:
            super().execute(word)

    def record_call(self, target):
        if target in (SIN, WRAP):
            args = (self.f[12],)
        else:
            args = tuple(self.arguments({ENTRY: 1, COLOR: 4}[target]))
        self.calls.append((target, args))

    def hook(self, target):
        assert target in (SIN, COLOR)
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.f[:20] = [0xA6000000+i for i in range(20)]
        if target == SIN:
            self.f[0] = bits(next(self.samples))


class CycleTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()
        for addr, offset, size in [(ENTRY, 0xFF900, 672), (TABLE, 0x22EFA8, 392),
                                   (TAU, 0x24A164, 4), (WRAP, 0x172018, 96),
                                   (0x15149264, 0x176714, 180)]:
            start = elf_slot_offset(elf, addr, size)
            if elf[start:start+size] != rom[offset:offset+size]:
                raise AssertionError(hex(addr))
        cls.body = struct.unpack_from('>168I', rom, 0xFF900)
        cls.window = struct.unpack_from('>11I', rom, 0x176740)
        cls.wrap = struct.unpack_from('>24I', rom, 0x172018)
        cls.table = rom[0x22EFA8:0x22F130]
        assert struct.unpack_from('>I', cls.table, 180)[0] == ENTRY
        assert struct.unpack_from('>I', rom, 0x24A164)[0] == 0x40C90FDB

    def check(self, samples, step, base, index=None):
        mem = {STACK+i: (i*17+0xA3) & 255 for i in range(-128, 64)}
        mem.update({TABLE+i: x for i,x in enumerate(self.table)})
        mem.update({RECORD+i: (17*i+7)&255 for i in range(128)})
        mem[RECORD+17] = 45 if index is None else index
        tau = floating(0x40C90FDB)
        angles = [0.0, tau, 1.25]
        scale = [41.0, 37.0, 7.25]
        speed = [-1.25, 0.25, 4.0]
        for i,x in enumerate(base+scale+angles+speed):
            put(mem, RECORD+40+i*4, bits(x))
        put(mem, TAU, bits(tau))
        put(mem, DELTA, bits(step))
        want = dict(mem)
        link = index is not None
        code = {WRAP+4*i: w for i,w in enumerate(self.wrap)}
        if link:
            code.update({ENTRY+4*i: w for i,w in enumerate(self.body)})
            code[END] = 0
        vm = CycleMachine(self.window if link else self.body, mem,
                          entry=WINDOW if link else ENTRY, connected=code, arguments=(RECORD,))
        vm.samples = iter(samples)
        if link:
            vm.code = WindowCode(vm.code, vm)
            vm.code.ends = (END,)
            with self.assertRaises(WindowBoundary):
                vm.run()
        else:
            vm.run()
        self.assertEqual(vm.r[29], STACK)
        self.assertEqual(vm.csr, 4)
        if index == 255:
            self.assertEqual(vm.calls, [])
            self.assertEqual(public(vm.memory), public(want))
            return
        calls = [(ENTRY, (RECORD,))] if link else []
        calls.extend((SIN, (bits(x),)) for x in angles)
        channels = []
        for bias, factor, sample in zip(base, scale, samples):
            x = int(single(single(bias)+single(factor*sample)))
            channels.append(x & 255 if 0 <= x < 2**32 else 255)
        calls.append((COLOR, tuple(channels+[0])))
        for i,(x,rate) in enumerate(zip(angles,speed)):
            x = single(x+single(rate*step))
            calls.append((WRAP, (bits(x),)))
            while x > tau:
                x = single(x-tau)
            while x < 0:
                x = single(x+tau)
            put(want, RECORD+64+i*4, bits(x))
        self.assertEqual(vm.calls, calls)
        self.assertEqual(public(vm.memory), public(want))

    def test_channels(self):
        for step in (0, 0.5, 1, 4):
            for samples in [(0, 1, -1), (-1, 0.5, 0.25), (1, -1, 0), (0.25, 0.5, 0.75)]:
                for base in ([64.5, 128.75, 192.5], [0, 255, 256], [-255, 512, 2**31], [2**32, 2**23, 0.5]):
                    self.check(samples, step, base)

    def test_table(self):
        for index in (45, 255):
            for step in (0, 0.5, 1, 4):
                self.check((1, -1, 0.5), step, [64, 128, 192], index)

    def test_native(self):
        self.fixture = (self.conker/'src/game/generated_FF900.c').read_text() + DRIVER
        self.run_host(CASES)


DRIVER = r'''
f32 D_800BE9A4;
static int error, mask, wraps, color[4], submitted;
static struct { u8 header[40]; ColorCycle cycle; } record;
static f32 samples[3], inputs[3];

f32 sinf(f32 x) {
    int i = x == 0.0f ? 0 : x == 1.0f ? 1 : x == 2.0f ? 2 : 3;
    if (i > 2 || submitted || mask & (1<<i)) {
        error = 1;
        return 0.0f;
    }
    mask |= 1<<i;
    return samples[i];
}

void func_1515D4D4(s32 red, s32 green, s32 blue, u8 priority) {
    if (mask != 7 || wraps || submitted++) error = 2;
    color[0] = red;
    color[1] = green;
    color[2] = blue;
    color[3] = priority;
}

f32 func_15144B68(f32 x) {
    if (submitted != 1 || wraps > 2) {
        error = 3;
        return 0.0f;
    }
    inputs[wraps++] = x;
    return x + 8.0f;
}
'''

CASES = r'''
int i, j, k;
ColorCycle *c = &record.cycle;
static f32 values[] = {-1.0f, -0.5f, 0.0f, 0.25f, 1.0f};
for (k=0; k<4; ++k) for (i=0; i<5; ++i) {
    D_800BE9A4 = k * 0.5f;
    error = mask = wraps = submitted = 0;
    for (j=0; j<3; ++j) {
        c->base[j] = 64.5f + 64.0f*j;
        c->scale[j] = 13.0f + 5.25f*j;
        c->angle[j] = j;
        c->speed[j] = 0.75f*j - 0.5f;
        samples[j] = values[(i+j)%5];
    }
    func_150D2450((u8 *)&record);
    if (error || mask!=7 || wraps!=3 || submitted!=1 || color[3]!=0) return 10+i;
    for (j=0; j<3; ++j) {
        if (color[j]!=(int)(c->base[j]+samples[j]*c->scale[j])) return 20+j;
        if (inputs[j]!=j+D_800BE9A4*c->speed[j]) return 30+j;
        if (c->angle[j]!=inputs[j]+8.0f) return 40+j;
    }
}
'''
