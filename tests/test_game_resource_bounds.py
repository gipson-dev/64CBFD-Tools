"""Verify the record bounds builder against the retail o32 matrix calls."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, RECORD, OUTPUT = 0x15017FA4, 0x110000, 0x120000
POINT, PRODUCT, SCALE, TRANSLATE, ROTATE = 0x150A7960, 0x150A7A48, 0x150A7CB0, 0x150A7DA0, 0x150A8050
LENGTHS = {POINT: 40, PRODUCT: 78, SCALE: 20, TRANSLATE: 20, ROTATE: 84}
MATRIX, TEMP = STACK-0x110+0xac, STACK-0x110+0x6c
# Controlled rotation outputs include a quarter turn and fractional, signed terms.
MATRICES = [(1, 0, 0, 0, 1, 0, 0, 0, 1),
            (0, 1, 0, -1, 0, 0, 0, 0, 1),
            (0, 0, -1, 0, -1, 0, -1, 0, 0),
            (0.5, 0.5, -0.5, -0.5, 0.75, 0.5, 0.25, -0.5, 0.75)]
CASES = [(kind | 0xac, mode, dims) for kind in range(4) for mode in range(4)
         for dims in ((0, 0, 0), (7, 11, 3), (-9, -5, 12), (1, 1, 1), (32767, 3, -32768))]
ORIGIN = (-130, 29, 400)
ANGLES = (bits(-12.5), bits(47.25))


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


class BoundsGuest(CameraRibbonOracle):
    def __init__(self, code, helpers, case):
        flags, mode, dims = case
        memory = {}
        for addr, size in ((STACK-0x180, 0x1a0), (RECORD, 52), (OUTPUT, 40)):
            memory.update(dict.fromkeys(range(addr, addr+size), 0x5a))
        super().__init__(code, memory, phase=0, entry=ENTRY, args=(RECORD, OUTPUT), connected=helpers)
        self.mode = mode
        for i, v in enumerate(ORIGIN+dims):
            self.put(RECORD+2*i, v & 65535, 2)
        self.put(RECORD+12, ANGLES[0], 4)
        self.put(RECORD+16, ANGLES[1], 4)
        self.put(RECORD+21, flags, 1)
        self.events.clear()

    def execute(self, word):
        if word >> 21 == 0x230 and word & 63 == 6:  # mov.s
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31]
        else:
            super().execute(word)

    def record_call(self, target):
        if target == PRODUCT:
            args = tuple(self.arguments(3))
            assert args in ((TEMP, MATRIX, MATRIX), (MATRIX, TEMP, MATRIX))
            self.calls.append((target, int(args[0] == MATRIX)))
            return
        ptr, x, y, z = self.arguments(4)
        assert ptr == (TEMP if target in (TRANSLATE, ROTATE) else MATRIX)
        self.calls.append((target, x, y, z))

    def hook(self, target):
        assert target == ROTATE
        for i in range(4):
            for j in range(4):
                v = MATRICES[self.mode][3*i+j] if i < 3 and j < 3 else int(i == j)
                self.put(TEMP+16*i+4*j, bits(v), 4)
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20

    def limits(self):
        return [self.get(OUTPUT+26+2*i, 2) for i in range(6)]


class ResourceBoundsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 265)
        cls.helpers = {}
        for pc, n in LENGTHS.items():
            if pc != ROTATE:
                cls.helpers.update(zip(range(pc, pc+n*4, 4), words(cls.rom, pc, n)))

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_15017FA4'], ENTRY)
        for pc, n in [(ENTRY, 267), (0x15017B20, 289), *LENGTHS.items()]:
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        self.assertEqual(words(self.rom, 0x15017b9c, 3), [0x02002025, 0x0d405fe9, 0x026e2821])
        self.assertEqual(words(self.rom, ENTRY+1060, 2), [0, 0])
        data, refs = payload(C/'build/src/game_44C40.c.o', 'func_15017FA4')
        self.assertEqual(len(refs), 12)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_15017FA4' for r in csv.DictReader(ledger)))

    def test_paths(self):
        visited = set()
        for case in CASES:
            flags, mode, (x, y, z) = case
            kind = flags & 3
            guest = BoundsGuest(self.code, self.helpers, case).run()
            visited.update(guest.visits)
            expected = []
            if kind in (0, 2):
                expected.extend([(TRANSLATE, 0, bits(1), 0),
                                 (SCALE, bits(x), bits(y*0.5), bits(x if kind == 0 else z)),
                                 (PRODUCT, 0), (ROTATE, *ANGLES, 0), (PRODUCT, 1)])
            elif kind == 1:
                expected.append((SCALE, bits(x), bits(x), bits(x)))
            if kind != 3:
                for i in range(8):
                    expected.append((POINT, *(bits(1 if i & mask else -1) for mask in (1, 2, 4))))
            self.assertEqual(guest.calls, expected)
            if kind == 3 or (x, y, z) == (0, 0, 0):
                self.assertEqual(guest.limits(), [v & 65535 for v in ORIGIN for _ in range(2)])
            for off in (*range(26), 38, 39):
                self.assertEqual(guest.get(OUTPUT+off, 1), 0x5a)
        # IDO copies the target's first instruction into a likely delay slot.
        # The taken edge skips that copy and the other path jumps past it.
        for branch, unused in ((12, 23), (202, 208), (221, 227)):
            self.assertEqual(self.code[branch+1], self.code[unused])
            self.assertEqual(branch+1+(self.code[branch] & 65535), unused+1)
            self.assertEqual(self.code[unused-2] >> 16, 0x1000)
            self.assertGreater(self.code[unused-2] & 65535, 1)
        active = {(pc-ENTRY)//4 for pc in visited if ENTRY <= pc < ENTRY+1060}
        self.assertEqual(active, set(range(265))-{23, 208, 227})

    def test_native(self):
        owner = (C/'src/game_44C40.c').read_text()
        record = owner[owner.index('typedef struct {\n    s16 x, y, z;'):owner.index('void func_15017B20(')]
        bounds = owner[owner.index('typedef struct {\n    u64 overlaps'):owner.index('extern ResourceBounds44C40')]
        fragment = owner[owner.index('void func_150A7CB0('):]
        rows = []
        for case in CASES:
            flags, mode, dims = case
            guest = BoundsGuest(self.code, self.helpers, case).run()
            trace = [v for call in guest.calls for v in call]
            csv_ints = lambda values: ','.join(map(str, values))
            rows.append('{%d,{%s},{%s},{%s},%d,{%s}}' %
                        (flags, csv_ints(dims), csv_ints(MATRICES[mode]), csv_ints(guest.limits()),
                         len(trace), csv_ints(trace) or '0'))
        source = """
typedef float f32;
typedef unsigned char u8;
typedef unsigned int u32;
typedef signed short s16;
typedef unsigned short u16;
typedef int s32;
typedef unsigned long long u64;
""" + record + bounds + fragment + """
typedef char Sizes[sizeof(ResourceRecord44C40)==52 && sizeof(ResourceBounds44C40)==40 ? 1 : -1];
static const struct Case {
    u8 flags;
    s16 dims[3];
    f32 rotation[9];
    u16 expected[6];
    int n;
    u32 trace[52];
} cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed;
static f32 (*lastScale)[4];
static f32 (*scratch)[4];
static void check(u32 v) {
    if(pos>=row->n || row->trace[pos++]!=v) failed=1;
}
static void args(u32 target,f32 a,f32 b,f32 c) {
    union { f32 f; u32 u; } v;
    check(target);
    v.f=a; check(v.u); v.f=b; check(v.u); v.f=c; check(v.u);
}
static void identity(f32 m[4][4]) {
    for(int i=0;i<4;i++) for(int j=0;j<4;j++) m[i][j]=(i==j);
}
void func_150A7DA0(f32 m[4][4],f32 a,f32 b,f32 c) {
    args(0x150A7DA0,a,b,c);
    scratch=m;
    identity(m); m[3][0]=a; m[3][1]=b; m[3][2]=c;
}
void func_150A7CB0(f32 m[4][4],f32 a,f32 b,f32 c) {
    args(0x150A7CB0,a,b,c);
    lastScale=m;
    identity(m); m[0][0]=a; m[1][1]=b; m[2][2]=c;
}
void func_150A7A48(f32 a[4][4],f32 b[4][4],f32 dest[4][4]) {
    f32 t[4][4];
    check(0x150A7A48); check(a==lastScale);
    if(dest!=lastScale || a==b || (a!=scratch && b!=scratch)) failed=1;
    for(int i=0;i<4;i++) for(int j=0;j<4;j++) {
        t[i][j]=0;
        for(int k=0;k<4;k++) t[i][j]+=a[i][k]*b[k][j];
    }
    for(int i=0;i<4;i++) for(int j=0;j<4;j++) dest[i][j]=t[i][j];
}
void func_150A8050(f32 m[4][4],f32 a,f32 b,f32 c) {
    args(0x150A8050,a,b,c);
    if(m!=scratch) failed=1;
    identity(m);
    for(int i=0;i<3;i++) for(int j=0;j<3;j++) m[i][j]=row->rotation[i*3+j];
}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c) {
    args(0x150A7960,x,y,z);
    if(m!=lastScale) failed=1;
    f32 *out[]={a,b,c};
    for(int j=0;j<3;j++) *out[j]=(x*m[0][j]+y*m[1][j])+(z*m[2][j]+m[3][j]);
}
static int run(void) {
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        ResourceRecord44C40 r={0};
        ResourceBounds44C40 b;
        for(int i=0;i<40;i++) ((u8 *)&b)[i]=0x5a;
        r.x=-130; r.y=29; r.z=400;
        r.radiusX=row->dims[0]; r.height=row->dims[1]; r.radiusZ=row->dims[2];
        r.angle0=-12.5f; r.angle1=47.25f; r.flags=row->flags;
        pos=failed=0; lastScale=scratch=0;
        func_15017FA4(&r,&b);
        if(failed || pos!=row->n) return 1;
        u16 actual[]={b.minX,b.maxX,b.minY,b.maxY,b.minZ,b.maxZ};
        for(int i=0;i<6;i++) if(actual[i]!=row->expected[i]) return 1;
        for(int i=0;i<40;i++) if((i<26 || i>=38) && ((u8 *)&b)[i]!=0x5a) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'bounds.c', Path(temp)/'bounds'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
