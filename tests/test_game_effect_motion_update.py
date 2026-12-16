"""Check the effect update directly and through the signed callback index."""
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

ENTRY, WINDOW, END = 0x1518A5F4, 0x1515826C, 0x15158298
TABLE, DELTA, RATE, TICKS = 0x8008AE00, 0x800BE9A4, 0x800BE9A8, 0x800BE9E4
LIMIT, RECORD = 0x15158AFC, 0x30000


def single(x):
    return floating(bits(x))


class MotionMachine(FactoryOracle):
    def record_call(self, target):
        assert target in (ENTRY, LIMIT)
        self.calls.append((target, tuple(self.arguments(1))))

    def hook(self, target):
        raise AssertionError(hex(target))


class MotionTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.source = (root/'src/game/generated_1B7870.c').read_text()
        cls.rom = rom = (root/'conker.us.bin').read_bytes()
        elf = (root/'build/conker.us.elf').read_bytes()
        for addr, offset, size in [(ENTRY, 0x1B7AA4, 800), (TABLE, 0x22F8C0, 12),
                                   (LIMIT, 0x185FAC, 64), (0x15158224, 0x1856D4, 164)]:
            start = elf_slot_offset(elf, addr, size)
            if elf[start:start+size] != rom[offset:offset+size]:
                raise AssertionError(hex(addr))
        cls.body = struct.unpack_from('>200I', rom, 0x1B7AA4)
        assert struct.unpack_from('>I', rom, 0x22F8C4)[0] == ENTRY

    def check(self, body, ticks, step, rate, drag, timer, index=None):
        rom = self.rom
        mem = {STACK+i: (i*17+0xA3) & 255 for i in range(-256, 64)}
        mem.update({TABLE+i: x for i,x in enumerate(rom[0x22F8C0:0x22F8CC])})
        mem.update({RECORD+i: (17*i+7)&255 for i in range(-8, 328)})
        mem[RECORD+18] = 1 if index is None else index
        put(mem, RECORD+0x14, timer & 65535, 2)
        put(mem, RECORD+0xF8, 12, 2)
        put(mem, RECORD+0xFC, 21)
        mem[RECORD+0x3B] = 200
        pos = [-2.0, 16.5, 7.25]
        rot = [0.0, 1.5, -7.0]
        vel = [3.25, -2.25, 7.5]
        accel = [-3.5, 5.0, 0.75]
        for i,x in enumerate(pos):
            put(mem, RECORD+0x48+i*4, bits(x))
        for i,x in enumerate(rot+[2.5]+vel+accel+[-0.375,drag]):
            put(mem, RECORD+0x100+i*4, bits(x))
        put(mem, DELTA, bits(step))
        put(mem, RATE, bits(rate))
        put(mem, TICKS, ticks)
        want = dict(mem)
        link = index is not None
        helper = struct.unpack_from('>16I', rom, LIMIT-0x15000000+0x2D4B0)
        window = struct.unpack_from('>11I', rom, WINDOW-0x15000000+0x2D4B0)
        code = {LIMIT+4*i: w for i,w in enumerate(helper)}
        # The -1 sentinel branches past the callback's return-value test.
        if link:
            code.update({ENTRY+4*i: w for i,w in enumerate(body)})
            code[END] = code[0x151582A8] = 0
        vm = MotionMachine(window if link else body, mem, entry=WINDOW if link else ENTRY,
                           connected=code, arguments=(RECORD,))
        if link:
            vm.code = WindowCode(vm.code, vm)
            vm.code.ends = (END, 0x151582A8)
            with self.assertRaises(WindowBoundary):
                vm.run()
        else:
            vm.run()
        self.assertEqual(vm.r[29], STACK)
        if index == 255:
            self.assertEqual(vm.calls, [])
            self.assertEqual(public(vm.memory), public(want))
            return
        self.assertEqual(vm.r[2], 1)
        calls = [(ENTRY, (RECORD,))] if link else []
        self.assertEqual(vm.calls, calls+[(LIMIT, (RECORD,))])
        if timer < 12 and timer*21 < 200:
            want[RECORD+0x3B] = timer*21 & 255
        for i,v in enumerate(vel):
            after = single(v + single(-0.375*step)) if i == 1 else v
            for _ in range(ticks):
                after = single(after*single(drag))
            change = single(single(after-v)*single(rate))
            mid = single(v+single(single(0.5*change)*step))
            put(want, RECORD+0x110+i*4, bits(after))
            put(want, RECORD+0x48+i*4, bits(single(pos[i]+single(mid*step))))
            put(want, RECORD+0x100+i*4, bits(single(rot[i]+single(accel[i]*step))))
        self.assertEqual(public(vm.memory), public(want))

    def test_motion(self):
        for ticks in TICK_COUNTS:
            for step, rate, drag, timer in [(1, 1, 0.9, 2), (0, 2, 0, 14), (0.25, 4, 1, 11),
                                             (2, 0.5, -0.75, -1), (1.5, 0.67, 1.125, 12)]:
                self.check(self.body, ticks, step, rate, drag, timer)

    def test_table(self):
        for ticks in TICK_COUNTS:
            for index in (1, 255):
                self.check(self.body, ticks, 0.5, 2, 0.875, 3, index)

    def test_native(self):
        self.fixture = fixture(self.source)
        self.run_host(CASES)


TICK_COUNTS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 23)
DRIVER = r'''
f32 D_800BE9A4, D_800BE9A8;
s32 D_800BE9E4;
static int calls;
static struct {
    u8 header[0x48];
    EffectPoint1518A3C0 position;
    u8 retained54[0xAC];
    EffectDynamics1518A3C0 motion;
} record;

s32 func_15158AFC(u8 *p) {
    if (p != (u8 *)&record || calls++) calls = 99;
    /* Verify the snapshot follows the timer call even if the helper changes velocity. */
    record.motion.velocity.x = 3.25f;
    return 0;
}
'''
CASES = r'''
int i, j, k, n;
EffectDynamics1518A3C0 *m = &record.motion;
static f32 drags[] = {0.0f, 0.75f, 1.0f, -0.5f, 1.125f};
static f32 initial[] = {3.25f, -2.25f, 7.5f};
static f32 pos[] = {-2.0f, 16.5f, 7.25f};
static f32 rot[] = {0.0f, 1.5f, -7.0f};
static f32 accel[] = {-3.5f, 5.0f, 0.75f};
for (k=0; k<5; ++k) for (i=0; i<=17; ++i) {
    f32 step = k * 0.5f;
    calls = 0;
    D_800BE9A4 = step;
    D_800BE9A8 = 2.0f - k*0.25f;
    D_800BE9E4 = i;
    record.position = (EffectPoint1518A3C0){pos[0], pos[1], pos[2]};
    m->rotation = (EffectPoint1518A3C0){rot[0], rot[1], rot[2]};
    m->velocity = (EffectPoint1518A3C0){123.0f, initial[1], initial[2]};
    m->acceleration = (EffectPoint1518A3C0){accel[0], accel[1], accel[2]};
    m->value28 = -0.375f;
    m->value2C = drags[k];
    if (func_1518A5F4((u8 *)&record)!=1 || calls!=1) return 1;
    for (j=0; j<3; ++j) {
        f32 v = initial[j], change, mid;
        if (j==1) v += -0.375f * step;
        for (n=0; n<i; ++n) v *= drags[k];
        change = (v - initial[j])*D_800BE9A8;
        mid = initial[j] + (0.5f*change)*step;
        if (v!=(j==0?m->velocity.x:j==1?m->velocity.y:m->velocity.z)) return 10+j;
        if (pos[j]+mid*step!=(j==0?record.position.x:j==1?record.position.y:record.position.z)) return 20+j;
        if (rot[j]+accel[j]*step!=(j==0?m->rotation.x:j==1?m->rotation.y:m->rotation.z)) return 30+j;
    }
}
'''


def fixture(s):
    return ('#include <ultra64.h>\n'+s[s.index('typedef struct { f32 x, y, z; }'):s.index('typedef struct { s16 bytes;')]+
            s[s.index('extern f32 D_800BE9A4'):s.index('/* Build and submit')]+DRIVER)
