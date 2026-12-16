"""Material callback 8, intensity countdown and owner state notifications."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode

ENTRY, WINDOW, END = 0x150C73E0, 0x15030578, 0x150305A4
TABLE, RATE, DELTA = 0x800841C0, 0x800A04B0, 0x800BE9E4
RANDOM, AUDIO, SIGNAL = 0x150ADA20, 0x10010F30, 0x151616D0
STATE, OWNER = 0x30000, 0x50000


def single(x):
    return struct.unpack('>f', struct.pack('>f', x))[0]


class CountdownMachine(FactoryOracle):
    def record_call(self, target):
        count = {ENTRY: 2, RANDOM: 0, AUDIO: 5, SIGNAL: 3}[target]
        self.calls.append((target, tuple(x & 0xFFFFFFFF for x in self.arguments(count))))

    def hook(self, target):
        assert target in (SIGNAL, RANDOM, AUDIO)
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        if target == RANDOM:
            self.r[2] = next(self.randoms)
        self.f[:20] = [0xA6000000+i for i in range(20)]


class CountdownTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()
        for addr, offset, size in [(ENTRY, 0xF4890, 656), (TABLE, 0x228C80, 108), (RATE, 0x244F70, 4)]:
            start = elf_slot_offset(elf, addr, size)
            if elf[start:start+size] != rom[offset:offset+size]:
                raise AssertionError(hex(addr))
        cls.body = struct.unpack_from('>164I', rom, 0xF4890)
        cls.window = struct.unpack_from('>11I', rom, 0x5DA28)
        cls.table = rom[0x228C80:0x228CEC]
        assert struct.unpack_from('>I', cls.table, 32)[0] == ENTRY
        assert struct.unpack_from('>I', rom, 0x244F70)[0] == 0x3DCCCCCD

    def check(self, ticks, old, step, mode, flag, bit, index=None):
        mem = {STACK+i: (i*17+0xA3) & 255 for i in range(-128, 64)}
        mem.update({TABLE+i: x for i,x in enumerate(self.table)})
        mem[STATE+7] = index or 0
        mem[STATE+19] = mode
        put(mem, STATE+56, ticks)
        put(mem, STATE+60, old)
        put(mem, OWNER+740, flag)
        put(mem, DELTA, step)
        put(mem, RATE, 0x3DCCCCCD)
        want = dict(mem)
        link = index is not None
        code = {ENTRY+4*i: w for i,w in enumerate(self.body)} if link else {}
        vm = CountdownMachine(self.window if link else self.body, mem,
                              entry=WINDOW if link else ENTRY, connected=code, arguments=(STATE, OWNER))
        randoms = [0xFFFFFFF0 | bit, 0xABCDEF07]
        vm.randoms = iter(randoms)
        if link:
            vm.r[17], vm.r[18], vm.r[19] = STATE, 0xF00, OWNER
            vm.code = WindowCode(vm.code, vm)
            vm.code.ends = (END,)
            with self.assertRaises(WindowBoundary):
                vm.run()
            self.assertEqual(vm.r[18], 0 if index else 0xF00)
        else:
            vm.run()
        self.assertEqual(vm.r[29], STACK)
        if index == 0:
            self.assertEqual(vm.calls, [])
            self.assertEqual(public(vm.memory), public(want))
            return
        calls = [(ENTRY, (STATE, OWNER))] if link else []
        value = single(old/255)
        if ticks == 0:
            value = 0
        elif ticks < 60:
            calls.append((RANDOM, ()))
            value = (randoms.pop(0) & 1)*single(ticks/60)*0.25
        elif ticks < 300:
            value = single(single(single((ticks-60)/240)*0.75)+0.25)
        elif ticks < 330:
            value = 0.25 if value > 0.75 else single(value+0.25)
        else:
            value = single(value+single(single(1-value)*single(0.1)))
        if ticks:
            put(want, STATE+56, max(0, ticks-step))
            put(want, STATE+60, int(single(value*255)))
        if value and mode != 2:
            calls.extend([(RANDOM, ()), (AUDIO, (0x44B+(randoms.pop(0)&7), 32000, 64, 0, 0))])
        want[STATE+19] = 2 if value else 12
        if flag != int(bool(value)):
            calls.append((SIGNAL, (17, 64 if value else 65, 0)))
            put(want, OWNER+740, int(bool(value)))
        self.assertEqual(vm.calls, calls)
        self.assertEqual(vm.r[2], 0)
        self.assertEqual(public(vm.memory), public(want))

    def test_countdown(self):
        for ticks in (0, 1, 2, 59, 60, 61, 180, 299, 300, 329, 330, 331, 600):
            for old in (0, 191, 192, 255):
                for step, mode, flag, bit in ((0, 2, 1, 0), (1, 12, 0, 1), (ticks, 3, 2, 0), (700, 2, 0, 1)):
                    self.check(ticks, old, step, mode, flag, bit)

    def test_table(self):
        for ticks in (0, 59, 60, 299, 300, 329, 330):
            for index in (0, 8):
                for bit in (0, 1):
                    self.check(ticks, 192, 2, 12, 1, bit, index)

    def test_native(self):
        self.fixture = (self.conker/'src/game/generated_F4890.c').read_text() + DRIVER
        self.run_host(CASES)


DRIVER = r'''
f32 D_800A04B0 = 0.1f;
s32 D_800BE9E4;
static int error, picks, played, event, bit;
static struct { u8 before[19], mode, gap[36]; s32 ticks, intensity; } state;
static struct { u8 before[740]; s32 flag; } owner;

s32 func_150ADA20(void) {
    return picks++ ? 7 : bit;
}
u16 func_10010F30(s32 id, u16 volume, u8 pan, s16 d, u8 e) {
    if (id != 0x44B + (picks == 2 ? 7 : bit) || volume != 32000 ||
        pan != 64 || d || e || event || !picks) error = 1;
    played++;
    return 0xABCD;
}
void func_151616D0(u8 group, u8 id, s32 arg) {
    if (group != 17 || arg || event || state.mode != (id == 64 ? 2 : 12)) error = 2;
    event = id;
}
'''

CASES = r'''
static const int rows[][5] = {
    /* ticks, prior intensity, random bit, new intensity, active */
    {0, 201, 0, 201, 0}, {1, 0, 1, 1, 1}, {59, 80, 0, 0, 0},
    {59, 0, 1, 62, 1}, {60, 0, 0, 63, 1}, {180, 80, 1, 159, 1},
    {299, 0, 0, 254, 1}, {300, 191, 1, 254, 1}, {300, 192, 0, 63, 1},
    {329, 255, 1, 63, 1}, {330, 0, 0, 25, 1}, {600, 255, 1, 255, 1}
};
int i, mode, flag;
for (i=0; i<12; ++i) for (mode=0; mode<2; ++mode) for (flag=0; flag<3; ++flag) {
    int t = rows[i][0], active = rows[i][4], sound = active && !mode;
    error = picks = played = event = 0;
    bit = rows[i][2];
    D_800BE9E4 = 2;
    state.ticks = t;
    state.intensity = rows[i][1];
    state.mode = mode ? 2 : 12;
    owner.flag = flag;
    if (func_150C73E0((u8 *)&state, (u8 *)&owner) || error) return 10+i;
    if (state.ticks != (t>2 ? t-2 : 0) || state.intensity != rows[i][3]) return 30+i;
    if (state.mode != (active ? 2 : 12) || owner.flag != active) return 50+i;
    if (picks != (t>0 && t<60)+sound || played != sound) return 70+i;
    if (event != (flag==active ? 0 : active ? 64 : 65)) return 90+i;
}
'''
