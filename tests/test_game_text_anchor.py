"""Screen and projected text anchors, including the first-frame latch."""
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
ENTRY, PROJECT, CLAMP = 0x1516CC58, 0x1501A764, 0x1516D0CC
COS, SIN = 0x15047C00, 0x15047D60
R, A, V, C = 0x110000, 0x120000, 0x130000, 0x140000
OFFSETS = (64, 68, 80, 84, 88, 92, 96, 100, 104, 108)


class AnchorGuest(AreaOracle):
    def execute(self, word):
        fmt, ft, fs, fd = [(word >> i) & 31 for i in (21, 16, 11, 6)]
        if word >> 26 == 17 and fmt == 16 and word & 63 == 33:
            self.f[fd:fd+2] = struct.unpack("<II", struct.pack("<d", floating(self.f[fs])))
        elif word >> 26 == 17 and fmt == 17 and word & 63 == 60:
            def double(i):
                return struct.unpack("<d", struct.pack("<II", *self.f[i:i+2]))[0]
            self.condition = double(fs) < double(ft)
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        result = 0
        if target == PROJECT:
            assert self.r[4:8] == [0, bits(11.), bits(-12.), bits(13.)]
            for j, value in enumerate((21.25, -8.75, 999.)):
                self.put(self.get(self.r[29]+16+4*j, 4), bits(value), 4)
        elif target == CLAMP:
            assert self.r[4:8] == [R, R+92, R+96, R+88]
            self.trace.extend(self.get(R+i, 4) for i in (92, 96, 88))
            self.put(R+92, bits(-14.25), 4)
            self.put(R+96, bits(19.125), 4)
        else:
            assert target in (COS, SIN)
            self.trace.append(self.f[12])
            result = bits(-0.625 if target == COS else 0.75)
        self.f[:20] = [0xDEADBEEF]*20
        self.f[0] = result
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xABCD0000+i


def fixture(i):
    flags = (0, 0x8000, 0, 0x18000)[i % 4]
    angle = (-271., -180., -91., -90., -89., -1., 0., 89., 90., 91., 180., 181., 270., 360., 25., 100.)[i//4 % 16]
    return flags, (i >> 1) & 1, angle, i % 3


def simulate(words, pool, i):
    flags, initialized, angle, slot = fixture(i)
    memory = {}
    for start, size in ((STACK-96, 116), (R, 112), (A, 64), (V, 12), (C, 896),
                        (0x800CC310+812*slot, 4), (0x800DBFF0, 4), (0x800BE628, 4),
                        (0x8009055C, 10), (0x8009057C, 10)):
        memory.update(dict.fromkeys(range(start, start+size), 0))
    memory.update(enumerate(pool, 0x800A6DBC))
    vm = AnchorGuest(words, memory, (R,), entry=ENTRY, phase=i//64*8)
    vm.trace = []
    for addr, value in ((R+16, A), (A, flags), (0x800DBFF0, C), (0x800BE628, V)):
        vm.put(addr, value, 4)
    for j, value in enumerate((11., -12., 13.)):
        vm.put(A+12+j*4, bits(value), 4)
        vm.put(A+24+j*4, A+40+j*4, 4)
    for j, value in enumerate((25., 80., angle)):
        vm.put(A+40+j*4, bits(value), 4)
    vm.put(A+9, slot, 1)
    vm.put(R+31, initialized, 1)
    for addr, value in ((V+4, 320.), (V+8, 240.), (C+892, 12.), (0x800CC310+812*slot, angle+192.),
                        (R+56, 77.), (R+60, 39.), (R+100, 44.), (R+104, 55.), (R+108, angle)):
        vm.put(addr, bits(value), 4)
    for addr, value in ((0x80090562, 12), (0x80090564, 23), (0x80090582, 7), (0x80090584, 17)):
        vm.put(addr, value, 2)
    vm.events.clear()
    vm.run()
    expected = [PROJECT, CLAMP] if not flags else ([CLAMP] if flags & 65536 else [])
    assert vm.calls == expected + [COS, SIN]
    if not expected:
        vm.trace[:0] = [0]*3
    row = vm.trace + [vm.get(R+31, 1)] + [vm.get(R+k, 4) for k in OFFSETS]
    return row, vm.visits



class TextAnchorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for address, offset, size in ((ENTRY, 0x19A108, 1140), (0x800A6DBC, 0x24B87C, 40)):
            start = elf_slot_offset(elf, address, size)
            assert elf[start:start+size] == rom[offset:offset+size]
        cls.words = struct.unpack_from(">285I", rom, 0x19A108)
        cls.pool = rom[0x24B87C:0x24B8A4]
        src = (c / "src/game/generated_197C20.c").read_text()
        metrics = src.rindex("typedef struct", 0, src.index("} TextMetrics;"))
        end = src.index("\n", src.index("extern TextMetrics D_8009055C"))
        cls.fragment = src[metrics:end+1] + src[src.rindex("typedef struct", 0, src.index("} TextAnchor;")):
                           src.index("\n}", src.index("void func_1516CC58("))+2]

    def test_latch(self):
        seen = set()
        for i in range(128):
            row, visited = simulate(self.words, self.pool, i)
            seen.update((pc-ENTRY)//4 for pc in visited)
            flags, initialized, angle, slot = fixture(i)
            self.assertEqual(row[5], initialized if flags else 1)
            xy = (44., 55.) if flags or initialized else (21.25, -8.75)
            self.assertEqual(row[-3:], [bits(v) for v in (*xy, angle)])
        # Two branch copies and unsigned correction paths after zero-extending loads.
        self.assertEqual(set(range(285))-seen, {47, 53, *range(183, 187), *range(193, 196),
                                              *range(211, 214), *range(220, 223)})

    def test_native(self):
        rows = []
        for i in range(128):
            flags, initialized, angle, slot = fixture(i)
            trace, _ = simulate(self.words, self.pool, i)
            rows.append("{" + ",".join(map(str, [flags, initialized, bits(angle), slot]+trace)) + "}")
        source = """#include <ultra64.h>
#include "structs.h"
""" + self.fragment + """
static const u32 cases[][20] = {
""" + ",\n".join(rows) + """
};
TextMetrics D_8009055C, D_8009057C;
TextDirection D_800CC310[3];
static struct108 camera;
struct108 *D_800DBFF0 = &camera;
s32 D_800BE628;
static TextViewport viewport;
f32 D_800A6DC0=0.01745329238f, D_800A6DD0=0.01745329238f;
f32 D_800A6DD4=3.141592741f, D_800A6DD8=1.15f, D_800A6DDC=3.141592741f, D_800A6DE0=1.04f;
f64 D_800A6DC8=-90.0;
static TextClampRecord record;
static TextAnchor anchor;
static int failed, stage;
static const u32 *trace;
static u32 raw(f32 x) { union { f32 f; u32 u; } v={x}; return v.u; }
void func_1501A764(s16 view,f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c) {
    if(stage++!=0 || view || x!=11 || y!=-12 || z!=13) failed=1;
    *a=21.25f; *b=-8.75f; *c=999;
}
void func_1516D0CC(TextClampRecord *r,f32 *x,f32 *y,f32 *a) {
    if(stage++!=1 || r!=&record || x!=&r->x || y!=&r->y || a!=&r->angle ||
       raw(*x)!=trace[0] || raw(*y)!=trace[1] || raw(*a)!=trace[2]) failed=1;
    *x=-14.25f; *y=19.125f;
}
f32 cosf(f32 a) {
    if(stage++!=2 || raw(a)!=trace[3]) failed=1;
    return -0.625f;
}
f32 sinf(f32 a) {
    if(stage++!=3 || raw(a)!=trace[4]) failed=1;
    return 0.75f;
}
static int run(void) {
    f32 x=25, y=80;
    D_800BE628=(s32)&viewport;
    viewport.width=320; viewport.height=240;
    D_8009055C.width=12; D_8009055C.height=23;
    D_8009057C.width=7; D_8009057C.height=17;
    camera.unk37C=12;
    for (int i=0;i<128;i++) {
        const u32 *row=cases[i];
        union {u32 u; f32 f;} angle={row[2]};
        trace=row+4;
        anchor.flags=row[0]; anchor.slot=row[3];
        anchor.x=11; anchor.y=-12; anchor.z=13;
        anchor.horizontal=&x; anchor.vertical=&y; anchor.rotation=&angle.f;
        record.anchor=&anchor; record.initialized=row[1];
        record.width=77; record.height=39;
        record.projectedX=44; record.projectedY=55; record.relativeAngle=angle.f;
        D_800CC310[anchor.slot].angle=angle.f+192;
        stage=anchor.flags ? (anchor.flags & 65536 ? 1 : 2) : 0;
        func_1516CC58(&record);
        if(failed || stage!=4 || record.initialized!=trace[5]) return 1;
        f32 fields[]={record.originX,record.originY,record.drawX,record.drawY,record.angle,
                      record.x,record.y,record.projectedX,record.projectedY,record.relativeAngle};
        for(int j=0;j<10;j++) if(raw(fields[j])!=trace[j+6]) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src, exe = Path(tmp)/"anchor.c", Path(tmp)/"anchor"
            src.write_text(source + START)
            for opt in ("-O0", "-O2", "-O3"):
                subprocess.run([*native_command(opt), "-mstackrealign", str(src), "-o", str(exe)],
                               cwd=ROOT, check=True)
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
