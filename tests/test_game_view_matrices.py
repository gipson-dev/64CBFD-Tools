"""Compare matrix helper calls and parent-relative writeback with the US view loop."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x15113218
VIEW, RESET, BUILD, PACK, SCALE, SHIFT = (0x150859AC, 0x150A7B80, 0x1511490C,
                                          0x150A7790, 0x150A7CB0, 0x150442C0)
RECORDS, ROOTS, PAGES, PARENT = 0x110000, 0x120000, 0x130000, 0x140000
KINDS = (0, 1, 2, 3, 4, 100, 101, 124, 125, 255)


class MatrixGuest(AreaOracle):
    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        a, b, c, d = self.r[4:8]
        result = 0
        if target == VIEW:
            assert a < 4 and b == 0
            self.trace.append(10+a)
            result = self.mask >> a & 1
        elif target == RESET:
            self.trace.append(100+(a-PAGES)//64)
        elif target == BUILD:
            index = (b-RECORDS)//160
            assert b == RECORDS+index*160
            self.trace.append(200+index)
            for j in range(3):
                self.put(a+48+4*j, bits(index+j), 4)
            if self.flip:
                self.put(0x800BE9C0, self.get(0x800BE9C0, 1)^1, 1)
        elif target == SCALE:
            assert [b, c, d] == list(map(bits, (2., 3., 4.)))
            self.trace.append(300)
        elif target == SHIFT:
            assert b == d == 0 and c == bits(-7.)
            self.trace.append(400)
            self.put(a+52, bits(floating(self.get(a+52, 4))-7.), 4)
        else:
            assert target == PACK and (b-PAGES) % 64 == 0
            self.trace.append(500+(b-PAGES)//64)
            self.trace.extend(self.get(a+48+4*j, 4) for j in range(3))
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xABCD0000+j
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2] = result


def simulate(words, n, phase=0):
    memory = {}
    for base, size in ((STACK-224, 256), (RECORDS, 1600), (ROOTS, 256), (PARENT, 64),
                       (0x80082FA0, 4), (0x800BE9C0, 1), (0x80089240, 24),
                       (0x800DBEE8, 160), (0x800CC2D0+812, 500), (0x800CC2D0+24*812, 500)):
        memory.update(dict.fromkeys(range(base, base+size), 0))
    vm = MatrixGuest(words, memory, (), entry=ENTRY, phase=phase)
    vm.trace = []
    vm.mask = n % 16
    vm.flip = n & 16
    put = vm.put
    put(0x80082FA0, (n//16)%5-1, 4)
    put(0x800BE9C0, n//2 % 2, 1)
    put(0x800DBEF4, RECORDS, 4)
    for i, kind in enumerate(KINDS):
        r = RECORDS+i*160
        put(r+78, kind, 1)
        put(r+112, int(i == n%11), 1)
        for j in range(3):
            put(r+44+j*4, bits(2+j), 4)
    for i in range(4):
        put(0x800DBEE8+i*2, 10 if i != n%4 else 0, 2)
        put(0x80089240+i*4, ROOTS+i*4, 4)
        put(ROOTS+i*4, ROOTS+32+i*40, 4)
        for j in range(10):
            put(ROOTS+32+i*40+j*4, (j+i)%10, 2)
    for i in range(2):
        put(0x80089250+i*4, ROOTS+16+i*4, 4)
        put(ROOTS+16+i*4, PAGES+640*i, 4)
        actor = 0x800CC2D0+(1 if i == 0 else 24)*812
        put(actor+468, PARENT if i == n%2 else 0, 4)
        put(actor+144, -7, 2)
        for j in range(3):
            put(actor+20+4*j, bits(30+i+j), 4)
            put(PARENT+48+4*j, bits(-12.75+j*11), 4)
            put(0x800DBF08+64*i+48+4*j, bits(80+i+j), 4)
    vm.events.clear()
    vm.run()
    coords = [vm.get(RECORDS+i*160+16+j*2, 2) for i in range(10) for j in range(3)]
    return vm.trace, coords, vm.visits



class ViewMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        start = elf_slot_offset(elf, ENTRY, 940)
        assert elf[start:start+940] == rom[0x1406C8:0x140A74]
        cls.words = struct.unpack_from(">235I", rom, 0x1406C8)
        src = (c / "src/game/generated_13D350.c").read_text()
        cls.fragment = src[src.index("typedef struct {\n    u16 actor_index;"):src.index("#undef VIEW_MATRIX")]

    def test_views(self):
        seen = set()
        for i in range(128):
            trace, coords, visits = simulate(self.words, i, 8*(i % 2))
            seen.update((pc-ENTRY)//4 for pc in visits)
            if i < 16:
                self.assertFalse(trace)
                self.assertFalse(any(coords))
        self.assertEqual(set(range(235))-seen, {67, 73, 141})
        for i in (67, 73, 141):
            self.assertEqual(self.words[i-2] >> 16, 0x1000)

    def test_native(self):
        rows = []
        for i in range(128):
            trace, coords, _ = simulate(self.words, i)
            rows.append((len(trace), trace or [0], coords))
        source = """#include <ultra64.h>
extern s32 D_80082FA0;
extern u8 *D_800DBEF4;
void func_150A7CB0(f32 [4][4], f32, f32, f32);
""" + self.fragment + """
static const struct Row {u32 count, trace[256], coords[30];} rows[] = """ + array(rows) + """;
static const struct Row *row;
static u32 step;
static int n, failed;
s32 D_80082FA0;
u8 D_800BE9C0;
u16 D_800DBEE8[4];
static u8 records[1600] __attribute__((aligned(8))), parent[64] __attribute__((aligned(8)));
u8 *D_800DBEF4=records;
u8 D_800CC2D0[25*812] __attribute__((aligned(8)));
f32 D_800DBF08[2][4][4];
static ViewDrawItem151135C4 items[4][10], *lists[4];
ViewDrawItem151135C4 **D_80089240[4];
static Mtx pages[20], *roots[2];
Mtx **D_80089250[2];
static void event(u32 x) {
    if(step>=row->count || row->trace[step++]!=x) failed=1;
}
s32 func_150859AC(s16 view,s16 arg) {
    if(arg || (u16)view>=4) failed=1;
    event(10+view);
    return (n>>view)&1;
}
void func_150A7B80(u64 *p) { event(100+((Mtx *)p-pages)); }
void func_1511490C(f32 m[4][4],u8 *p) {
    int i=(p-records)/160;
    event(200+i);
    for(int j=0;j<3;j++) m[3][j]=i+j;
    if(n&16) D_800BE9C0^=1;
}
void func_150A7CB0(f32 m[4][4],f32 a,f32 b,f32 c) {
    if(a!=2 || b!=3 || c!=4) failed=1;
    event(300);
}
void func_150442C0(f32 m[4][4],f32 a,f32 b,f32 c) {
    if(a || b!=-7 || c) failed=1;
    event(400);
    m[3][1]+=b;
}
void guMtxF2L(f32 m[4][4], Mtx *p) {
    union {u32 u; f32 f;} v;
    event(500+(p-pages));
    for(int j=0;j<3;j++){v.f=m[3][j];event(v.u);}
}
static int run(void) {
    static const u8 kinds[]={0,1,2,3,4,100,101,124,125,255};
    for(n=0;n<128;n++){
        row=rows+n; step=failed=0;
        D_80082FA0=(n/16)%5-1;
        D_800BE9C0=n/2%2;
        for(int i=0;i<10;i++){
            u8 *r=records+i*160;
            r[78]=kinds[i];r[112]=i==n%11;
            for(int j=0;j<3;j++){
                ((f32 *)(r+44))[j]=2+j;
                ((s16 *)(r+16))[j]=0;
            }
        }
        for(int i=0;i<4;i++){
            D_800DBEE8[i]=i==n%4?0:10;
            D_80089240[i]=lists+i;lists[i]=items[i];
            for(int j=0;j<10;j++) items[i][j].actor_index=(i+j)%10;
        }
        for(int i=0;i<2;i++){
            u8 *a=D_800CC2D0+(i?24:1)*812;
            D_80089250[i]=roots+i;roots[i]=pages+10*i;
            *(u8 **)(a+468)=i==n%2?parent:NULL;
            *(s16 *)(a+144)=-7;
            for(int j=0;j<3;j++){
                ((f32 *)(a+20))[j]=30+i+j;
                ((f32 *)(parent+48))[j]=-12.75f+j*11;
                D_800DBF08[i][3][j]=80+i+j;
            }
        }
        func_15113218();
        if(failed || step!=row->count) return 1;
        for(int i=0;i<30;i++)
            if(((u16 *)(records+160*(i/3)+16))[i%3]!=row->coords[i]) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src, exe = Path(tmp)/'view.c', Path(tmp)/'view'
            src.write_text(source + START)
            for opt in ('-O0', '-O2', '-O3'):
                subprocess.run([*native_command(opt), '-mstackrealign', '-fno-strict-aliasing',
                                '-Wno-unused-variable', str(src), '-o', str(exe)], cwd=ROOT, check=True)
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
