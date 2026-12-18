"""Position-only arc callback and threshold behavior."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_arc_points import ArcGuest, fixture as arc_fixture
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
ENTRY, LINE, COS, SIN = 0x151B3FDC, 0x151B3A7C, 0x15047C00, 0x15047D60
ACTOR = 0x140000



def fixture(i):
    row = arc_fixture(i)
    row[6] = (0, 1, 0x12345678, 0xFFFFFFFF)[i//32]
    return row


def simulate(words, pool, i):
    x, y, z, squared, flags, reset, fallback, tick = fixture(i)
    memory = {}
    for start, size in ((STACK-384, 408), (ACTOR, 320), (0x800A5480, 12),
                        (0x800DBFF4, 4), (0x800BE9A4, 4)):
        memory.update(dict.fromkeys(range(start, start+size), 0))
    memory.update(enumerate(pool, 0x800AA3B0))
    vm = ArcGuest(words, memory, (ACTOR,), entry=ENTRY, phase=(i % 2)*8)
    vm.trace, vm.fallback = [], fallback
    vm.put(ACTOR+16, flags, 1)
    for j, val in enumerate((x, y, z)):
        vm.put(ACTOR+32+4*j, val, 4)
        vm.put(0x800A5480+4*j, bits(j+2.), 4)
    if i >= 64:
        for j, origin in enumerate((32., -10., 3.)):
            vm.put(ACTOR+20+4*j, bits(origin), 4)
            vm.put(ACTOR+32+4*j, bits(origin+floating((x, y, z)[j])), 4)
    for j in range(60):
        vm.put(ACTOR+72+4*j, bits((j-30)*0.125), 4)
    for addr, val in ((ACTOR+60, bits(-0.25)), (ACTOR+64, bits(0.75)),
                      (ACTOR+312, squared), (0x800DBFF4, reset), (0x800BE9A4, tick)):
        vm.put(addr, val, 4)
    vm.events.clear()
    vm.run()
    assert vm.calls in ([], [LINE], [SIN, COS]*10)
    trace = [vm.r[2], vm.get(ACTOR+16, 1), len(vm.calls)]
    trace += [vm.get(ACTOR+72+4*j, 4) for j in range(60)]
    return trace+vm.trace+[0]*(60-len(vm.trace)), vm.visits



def fragment(src):
    point = src[src.index("typedef struct { OwnerRibbonPosition32C8 position, velocity;"):
                src.index("} OwnerPoints3A7C;")+len("} OwnerPoints3A7C;")]
    vector = next(line for line in src.splitlines() if line.endswith("} OwnerRibbonPosition32C8;"))
    core = src[src.index("s32 func_151B3FDC("):src.index("\n}", src.index("s32 func_151B3FDC("))+2]
    return vector + "\n" + point + "\n" + core


class PositionArcTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for address, offset, size in ((ENTRY, 0x1E148C, 712), (0x800AA3B0, 0x24EE70, 8),
                                      (0x8008FB00, 0x2345C0, 4)):
            start = elf_slot_offset(elf, address, size)
            assert elf[start:start+size] == rom[offset:offset+size]
        assert struct.unpack_from(">I", rom, 0x2345C0)[0] == ENTRY
        cls.words = struct.unpack_from(">178I", rom, 0x1E148C)
        cls.pool = rom[0x24EE70:0x24EE78]
        cls.fragment = fragment((c / "src/game/generated_1E0560.c").read_text())

    def test_arc_paths(self):
        seen, calls = set(), set()
        for i in range(128):
            trace, visited = simulate(self.words, self.pool, i)
            seen.update((pc-ENTRY)//4 for pc in visited)
            calls.add(trace[2])
            self.assertEqual(trace[1], fixture(i)[4])
            self.assertEqual(trace[0], fixture(i)[6] if trace[2] == 1 else 1)
            if i % 8 == 1 and i//8 % 4 == 1:
                self.assertEqual(trace[2], 20)
        self.assertEqual(calls, {0, 1, 20})
        for j in range(60):
                if j % 6 >= 3:
                    self.assertEqual(trace[3+j], bits((j-30)*0.125))
        self.assertEqual(seen, set(range(178)))

    def test_native(self):
        rows = []
        for i in range(128):
            trace, _ = simulate(self.words, self.pool, i)
            rows.append("{" + ",".join(map(str, fixture(i)+trace)) + "}")
        source = """#include <ultra64.h>
f32 sqrtf(f32 x) { return __builtin_sqrtf(x); }
f32 fabsf(f32 x) { return __builtin_fabsf(x); }
f32 sinf(f32), cosf(f32);
s32 func_151B3A7C(u8 *);
""" + self.fragment + """
static const u32 cases[][131] = {
""" + ",\n".join(rows) + """
};
f32 D_800BE9A4;
s32 D_800DBFF4;
OwnerRibbonPosition32C8 D_800A5480={2,3,4};
static int failed, calls;
static const u32 *row;
static union { OwnerPoints3A7C owner; u32 words[80]; } data;
static u32 raw(f32 x) { union { f32 f; u32 u; } v={x}; return v.u; }
static f32 real(u32 x) { union { u32 u; f32 f; } v={x}; return v.f; }
s32 func_151B3A7C(u8 *actor) {
    if (actor!=(u8 *)&data || calls++) failed=1;
    data.owner.points[0].position.x=99;
    return row[6];
}
static f32 trig(f32 angle,int cosine) {
    if (calls>=20 || (calls%2==1)!=cosine || raw(angle)!=row[71+calls*2]) {
        failed=1; return 0;
    }
    return real(row[72+2*calls++]);
}
f32 sinf(f32 x) { return trig(x,0); }
f32 cosf(f32 x) { return trig(x,1); }
static int run(void) {
    for(int i=0;i<128;i++) { row=cases[i];
        calls=0;
        for(int j=0;j<80;j++) data.words[j]=0;
        for(int j=0;j<3;j++) data.words[8+j]=row[j];
        if(i>=64) {
            f32 origin[]={32,-10,3};
            for(int j=0;j<3;j++) {
                data.words[5+j]=raw(origin[j]);
                data.words[8+j]=raw(origin[j]+real(row[j]));
            }
        }
        data.words[78]=row[3]; data.owner.flags=row[4]; D_800DBFF4=row[5];
        D_800BE9A4=real(row[7]);
        data.words[15]=raw(-0.25f); data.words[16]=raw(0.75f);
        for(int j=0;j<60;j++) data.words[18+j]=raw((j-30)*0.125f);
        int result=func_151B3FDC((u8 *)&data);
        if(failed || (u32)result!=row[8] || data.owner.flags!=row[9] || (u32)calls!=row[10]) return 1;
        for(int j=0;j<60;j++) if(data.words[18+j]!=row[11+j]) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src, exe = Path(tmp)/"arc.c", Path(tmp)/"arc"
            src.write_text(source + START)
            for opt in ("-O0", "-O2", "-O3"):
                subprocess.run([*native_command(opt), "-mstackrealign", "-fno-math-errno",
                                "-fno-strict-aliasing", "-Wno-unused-variable", str(src), "-o", str(exe)],
                               cwd=ROOT, check=True)
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
