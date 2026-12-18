"""Ten-point arc callback and straight-line fallback."""
import math
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
ENTRY, LINE, COS, SIN = 0x151B42A4, 0x151B3A7C, 0x15047C00, 0x15047D60
ACTOR = 0x140000


class ArcGuest(AreaOracle):
    def execute(self, word):
        fs, fd = word >> 11 & 31, word >> 6 & 31
        if word >> 21 == 0x230 and word & 63 == 4:
            self.f[fd] = bits(math.sqrt(floating(self.f[fs])))
        elif word >> 21 == 0x230 and word & 63 == 5:
            self.f[fd] = self.f[fs] & 0x7FFFFFFF
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        result, value = 0, 0
        if target == LINE:
            assert self.r[4] == ACTOR
            result = self.fallback
            self.put(ACTOR+72, bits(99.), 4)
        else:
            assert target in (COS, SIN)
            angle = self.f[12]
            value = bits((math.cos if target == COS else math.sin)(floating(angle)))
            self.trace.extend([angle, value])
        self.f[:20] = [0xDEADBEEF]*20
        self.f[0] = value
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xABCD0000+i
        self.r[2] = result


def fixture(i):
    end = [(0, 1, 0), (3, 0, 4), (0, -4, 3), (-4, 3, 0),
           (0.0001, 0, 0), (0, 0, 0.00011), (5, 2, -1), (-3, -4, -5)][i % 8]
    return [*map(bits, end), bits([1., 6.25, 12., 99.][i//8 % 4]),
            0x91 | ((i//32 & 1)*2), i//64, i//16 % 2, bits([0., 0.25, 1.][i % 3])]


def simulate(words, pool, i):
    x, y, z, squared, flags, reset, fallback, tick = fixture(i)
    memory = {}
    for start, size in ((STACK-384, 408), (ACTOR, 320), (0x800A5480, 12),
                        (0x800DBFF4, 4), (0x800BE9A4, 4)):
        memory.update(dict.fromkeys(range(start, start+size), 0))
    memory.update(enumerate(pool, 0x800AA3B8))
    vm = ArcGuest(words, memory, (ACTOR,), entry=ENTRY, phase=(i % 2)*8)
    vm.trace, vm.fallback = [], fallback
    vm.put(ACTOR+16, flags, 1)
    for j, val in enumerate((x, y, z)):
        vm.put(ACTOR+32+4*j, val, 4)
        vm.put(0x800A5480+4*j, bits(j+2.), 4)
    for j in range(60):
        vm.put(ACTOR+72+4*j, bits((j-30)*0.125), 4)
    for addr, val in ((ACTOR+60, bits(-0.25)), (ACTOR+64, bits(0.75)),
                      (ACTOR+312, squared), (0x800DBFF4, reset), (0x800BE9A4, tick)):
        vm.put(addr, val, 4)
    vm.events.clear()
    vm.run()
    assert vm.calls in ([], [LINE], [SIN, COS, SIN]*10)
    trace = [vm.r[2], vm.get(ACTOR+16, 1), len(vm.calls)]
    trace += [vm.get(ACTOR+72+4*j, 4) for j in range(60)]
    return trace+vm.trace+[0]*(60-len(vm.trace)), vm.visits



def fragment(src):
    point = src[src.index("typedef struct { OwnerRibbonPosition32C8 position, velocity;"):
                src.index("} OwnerPoints3A7C;")+len("} OwnerPoints3A7C;")]
    vector = next(line for line in src.splitlines() if line.endswith("} OwnerRibbonPosition32C8;"))
    core = src[src.index("extern f32 D_800BE9A4;"):src.index("\n}", src.index("s32 func_151B42A4("))+2]
    return vector + "\n" + point + "\n" + core


class ArcTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for address, offset, size in ((ENTRY, 0x1E1754, 1332), (0x800AA3B8, 0x24EE78, 12),
                                      (0x8008FB04, 0x2345C4, 4)):
            start = elf_slot_offset(elf, address, size)
            assert elf[start:start+size] == rom[offset:offset+size]
        assert struct.unpack_from(">I", rom, 0x2345C4)[0] == ENTRY
        cls.words = struct.unpack_from(">333I", rom, 0x1E1754)
        cls.pool = rom[0x24EE78:0x24EE84]
        cls.fragment = fragment((c / "src/game/generated_1E0560.c").read_text())

    def test_arc_paths(self):
        seen, calls = set(), set()
        for i in range(128):
            trace, visited = simulate(self.words, self.pool, i)
            seen.update((pc-ENTRY)//4 for pc in visited)
            calls.add(trace[2])
            self.assertEqual(trace[1], 0x91)
            self.assertEqual(trace[0], fixture(i)[6] if trace[2] == 1 else 1)
            if i % 8 == 1 and i//8 % 4 == 1:
                self.assertEqual(trace[2], 30)
        self.assertEqual(calls, {0, 1, 30})
        self.assertEqual(set(range(333))-seen, {218})
        self.assertEqual(self.words[216] >> 16, 0x1000)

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
    if (calls>=30 || (calls%3==1)!=cosine || raw(angle)!=row[71+calls*2]) {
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
        data.words[78]=row[3]; data.owner.flags=row[4]; D_800DBFF4=row[5];
        D_800BE9A4=real(row[7]);
        data.words[15]=raw(-0.25f); data.words[16]=raw(0.75f);
        for(int j=0;j<60;j++) data.words[18+j]=raw((j-30)*0.125f);
        int result=func_151B42A4((u8 *)&data);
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
