"""Scene slot 8 object setup and nine motion effects."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
ENTRY, TABLE, POOL = 0x1500F40C, 0x800D98D0, 0x80096250
PAIR, OBJECT, ANGLE, EFFECT = 0x1500F378, 0x1500F290, 0x150484A0, 0x15189900
LAYOUT = "4H12I2H2I2H2I"


class MotionGuest(AreaOracle):
    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        index = self.calls.count(target) - 1
        result = 0
        angle = 0
        if target == PAIR:
            self.trace.extend(self.r[4:8])
        elif target == OBJECT:
            self.trace.extend([self.f[12], self.f[14], self.r[6]])
            result = 0 if self.case & (1 << index) else 0x200000 + 256*index
        elif target == ANGLE:
            self.trace.extend([self.f[12], self.f[14]])
            angle = bits(((self.case*9 + index) % 65 - 32) / 10.)
            self.trace.append(angle)
        else:
            assert target == EFFECT and self.r[5] == 1
            assert self.r[4] == self.r[29] + 40
            data = bytes(self.get(self.r[4]+i, 1) for i in range(80))
            self.trace.extend(struct.pack("<"+LAYOUT, *struct.unpack(">"+LAYOUT, data)))
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xABCD0000+j
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2], self.f[0] = result, angle


def simulate(words, pool, case):
    memory = dict.fromkeys(range(STACK-128, STACK+24), 0xA5)
    memory.update(dict.fromkeys(range(TABLE, TABLE+16), 0xA5))
    memory.update(enumerate(pool, POOL))
    vm = MotionGuest(words, memory, (), entry=ENTRY, phase=case % 2 * 8)
    vm.case, vm.trace = case, []
    vm.run()
    assert vm.calls == [PAIR]*2 + [OBJECT]*4 + [ANGLE, EFFECT]*9
    vm.trace.extend(vm.get(TABLE+4*i, 4) for i in range(4))
    return vm.trace, vm.visits



class SceneMotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for address, offset, size in ((ENTRY, 0x3C8BC, 1476), (POOL, 0x23AD10, 208),
                                      (0x80082DB0, 0x227870, 4), (0x1500E53C, 0x3B9EC, 48)):
            start = elf_slot_offset(elf, address, size)
            assert elf[start:start+size] == rom[offset:offset+size]
        assert struct.unpack_from(">I", rom, 0x227870)[0] == ENTRY
        cls.words = struct.unpack_from(">366I", rom, 0x3C8BC)
        cls.pool = rom[0x23AD10:0x23ADE0]
        src = (c / "src/game/generated_3C740.c").read_text()
        cls.fragment = src[src.index("extern void *D_800D98D0"):src.index("\n}", src.index("void func_1500F40C("))+2]

    def test_scene(self):
        for case in range(128):
            trace, visits = simulate(self.words, self.pool, case)
            self.assertEqual(set(visits), set(range(ENTRY, ENTRY+1464, 4)))
            self.assertEqual(trace[-4:], [0 if case & (1 << j) else 0x200000+256*j for j in range(4)])
            self.assertEqual(len(trace), 771)

    def test_native(self):
        rows = ["{" + ",".join(map(str, simulate(self.words, self.pool, case)[0])) + "}"
                for case in range(128)]
        source = """#include <ultra64.h>
typedef struct Object struct210;
void func_1500F378(s32, s32, s32, s32);
struct210 *func_1500F290(f32, f32, f32);
""" + self.fragment + "\nstatic const u32 traces[][771] = {" + ",\n".join(rows) + """};
void *D_800D98D0[4];
static int stage, row, cursor, failed;
static void check(u32 value) {
    if (cursor >= 771 || traces[row][cursor++] != value) failed = 1;
}
static void check_float(f32 value) {
    union { f32 f; u32 u; } v = {value};
    check(v.u);
}
void func_1500F378(s32 a, s32 b, s32 c, s32 d) {
    if (stage++ >= 2) failed = 1;
    check(a); check(b); check(c); check(d);
}
struct210 *func_1500F290(f32 x, f32 y, f32 z) {
    int index = stage++ - 2;
    if (index < 0 || index >= 4) { failed = 1; return 0; }
    check_float(x); check_float(y); check_float(z);
    return (struct210 *)(row & (1 << index) ? 0 : 0x200000 + 256*index);
}
f32 func_150484A0(f32 dx, f32 dz) {
    union { f32 f; u32 u; } angle;
    if (stage < 6 || stage % 2) failed = 1;
    stage++;
    check_float(dx); check_float(dz);
    if (cursor >= 771) { failed = 1; return 0; }
    angle.u = traces[row][cursor++];
    return angle.f;
}
void func_15189900(MotionSetup1500F40C *effect, u8 enabled) {
    if (!(stage % 2) || enabled != 1 || sizeof(*effect) != 80) failed = 1;
    stage++;
    for (int j=0; j<80; j++) check(((u8 *)effect)[j]);
}
static int run(void) {
    for (row=0; row<128; row++) {
        cursor = stage = failed = 0;
        for (int j=0; j<4; j++) D_800D98D0[j] = (void *)0xBAD;
        func_1500F40C();
        for (int j=0; j<4; j++) check((u32)D_800D98D0[j]);
        if (failed || stage != 24 || cursor != 771) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src, exe = Path(tmp)/"scene.c", Path(tmp)/"scene"
            src.write_text(source + START)
            for opt in ("-O0", "-O2", "-O3"):
                subprocess.run([*native_command(opt), "-mstackrealign", str(src), "-o", str(exe)],
                               cwd=ROOT, check=True)
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
