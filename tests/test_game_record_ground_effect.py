"""Script command 9 ground selection with controlled query, matrix and effect calls."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, signed
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, REC, TRI, VTX, SURF = 0x150e4928, 0x110000, 0x130000, 0x140000, 0x150000
MODE, INIT, RNG, QUERY = 0x1510f800, 0x150a44f0, 0x151ef610, 0x150a43e0
MATRIX, PROJECT, KIND, EMIT = 0x1511490c, 0x150a7960, 0x1510f8cc, 0x150e4550
FLOOR = -0x800000
MASK = 0xffffffff
CASES = [(delta, attempt, width, mode) for delta in (-160, -159, 0, 160, 320)
         for attempt in (1, 3, 5, 6) for width in (0, 1, 17, 65535)
         for mode in range(6)]


def rem(x, y):
    return abs(x) % y * (-1 if x < 0 else 1)


class GroundGuest(CameraRibbonOracle):
    def __init__(self, code, case):
        delta, self.attempt, self.width, self.ground_case = case
        self.slot = int(delta/160)
        self.frame = STACK + signed(code[0] | 0xffff0000)
        # Matrix, transform outputs and vertices are frame-relative. The previous
        # triangle, slot and points array stay relative to the incoming SP.
        assert STACK - self.frame in (288, 296)
        memory = dict.fromkeys(range(STACK-448, STACK+64), 0x5a)
        for start, length in ((REC, 160), (TRI, 48), (VTX, 64), (SURF, 16),
                              (0x800d3300, 48), (0x800dbe38, 16), (0x800dbef0, 8),
                              (0x800be9c0, 1), (0x800a1128, 4)):
            memory.update(dict.fromkeys(range(start, start+length), 0))
        self.heights = [(17, 511, 511), (-512, -513, -514), (FLOOR,)*3,
                        (16777217, 0, 2), (0, 0, 0), (FLOOR,)*3][self.ground_case]
        self.override = self.ground_case in (0, 1, 3)
        self.stale = TRI+24 if self.ground_case == 5 else 0
        for p, v in ((0x800dbef4, REC-delta), (0x800dbef0, 2), (0x800dbe3c, TRI),
                     (0x800a1128, bits(-10000.)), (REC+0x40, 0xabcde),
                     (REC+0x44, SURF if self.override else 0),
                     (REC+0x24, VTX), (STACK-32, self.stale)):
            put(memory, p, v)
        put(memory, REC+0x10, -32768, 2)
        put(memory, REC+0x14, 32767, 2)
        put(memory, REC+0x50, self.width, 2)
        put(memory, REC+0x58, 1, 2)
        put(memory, 0x800be9c0, 1, 1)
        for i, height in enumerate(self.heights):
            put(memory, 0x800d3300+16*i, height)
            put(memory, 0x800d3304+16*i, 0 if self.ground_case == 4 else TRI+12*(1+i))
            put(memory, SURF+4*i, 0xaabb00+i)
            for j in range(3):
                put(memory, TRI+12*(1+i)+4*j, 16*((i+j) % 3))
                put(memory, VTX+16*i+2*j, 100*i+j-121, 2)
        super().__init__(code, memory, entry=ENTRY, args=(REC,))
        self.n = self.rand = self.projected = 0
        self.values = (-2147483648, 2147483647, -31, 43, 0, 1, -123, 8, 19, -999)
        self.saved = self.f[20:]
        self.events.clear()

    def execute(self, word):
        if word & 0xfc0007ff == 0x1a:
            x, y = (signed(self.r[word >> shift & 31]) for shift in (21, 16))
            self.hi, self.lo = (rem(x, y) & MASK, int(x/y) & MASK) if y else (x & MASK, 0)
        elif word & 0xffff07ff == 0x10:
            self.r[word >> 11 & 31] = self.hi
        elif word & 0xfc00003f == 0xd:
            raise ZeroDivisionError(word >> 16 & 0x3ff)
        else:
            super().execute(word)

    def record_call(self, target):
        assert self.r[29] == self.frame
        if target == EMIT:
            args = (self.f[12], self.f[14], self.r[6], self.r[7], *self.arguments(7)[4:])
        else:
            args = tuple(self.arguments({MODE: 1, INIT: 3, RNG: 0, QUERY: 4, MATRIX: 2,
                                         PROJECT: 7, KIND: 1}[target]))
        self.calls.append((target, *args))

    def hook(self, target):
        args = self.calls[-1][1:]
        value = 0xdeadbeef
        if target == INIT:
            assert read(self.memory, args[1], 2) == self.slot
        elif target == RNG:
            value = self.values[self.rand]
            self.rand += 1
        elif target == QUERY:
            self.n += 1
            value = 3 if self.n == self.attempt else 0
        elif target == PROJECT:
            for j, addr in enumerate(args[4:]):
                self.put(addr, bits(10.75*self.projected+j-11.875), 4)
            self.projected += 1
        elif target == KIND:
            value = args[0] & 31
        elif target == EMIT and args[5]:
            for i in range(3):
                p = read(self.memory, args[5]+4*i)
                assert p == self.frame+0xb8+16*i
                assert all(read(self.memory, p+2*j, 2) == int(10.75*i+j-11.875) & 65535 for j in range(3))
                assert all(self.memory[p+j] == 0x5a for j in range(6, 16))
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20
        for j in range(4):
            self.put(self.frame+4*j, 0xbad00000+j, 4)
        self.r[2] = value & MASK

    def expected(self):
        if not 0 <= self.slot < 2:
            return []
        seq = [(MODE, 2), (INIT, 1, STACK-2, 0)]
        for i in range(min(self.attempt, 5)):
            x, z = -32768, 32767
            if self.width:
                seq.extend([(RNG,), (RNG,)])
                x += rem(self.values[i*2], self.width)*2-self.width
                z += rem(self.values[i*2+1], self.width)*2-self.width
            seq.append((QUERY, x & MASK, z & MASK, 1, STACK-2))
        if self.attempt > 5:
            return seq
        highest, winner = max((h, i) for i, h in enumerate(self.heights))
        if highest == FLOOR:
            height, valid, winner = -10000., bool(self.stale), 1
        else:
            height, valid = highest/256., self.ground_case != 4
        surface = 0xaabb00+winner if self.override else 0xabcde
        matrix = self.frame + 0x6c
        seq.append((MATRIX, matrix, REC))
        if valid:
            for i in range(3):
                seq.append((PROJECT, matrix, *(bits(100*((winner+i) % 3)+j-121) for j in range(3)),
                            self.frame+0xb4, self.frame+0xb0, self.frame+0xac))
        seq.extend([(KIND, surface), (EMIT, bits(x), bits(height), bits(z), 1, surface & 31,
                                      STACK-28 if valid else 0, 0)])
        return seq


class GroundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = list(struct.unpack_from('>229I', (C/'conker.us.bin').read_bytes(), 0x111dd8))

    def test_paths(self):
        visited = set()
        for case in CASES:
            g = GroundGuest(self.code, case)
            assert g.ground_case == case[3], (g.ground_case, case)
            before = g.memory.copy()
            g.run()
            self.assertEqual(g.calls, g.expected(), case)
            self.assertEqual(g.f[20:], g.saved)
            self.assertEqual({k: v for k, v in g.memory.items() if k not in range(STACK-448, STACK)},
                             {k: v for k, v in before.items() if k not in range(STACK-448, STACK)})
            visited.update(g.visits)
        # Width is unsigned and stable here. Word 137 duplicates the likely slot.
        self.assertEqual([i for i in range(229) if ENTRY+4*i not in visited],
                         [55, 59, 60, 61, 73, 77, 78, 79, 137])

    def test_changed_width(self):
        class ChangedWidth(GroundGuest):
            def hook(inner, target):
                super().hook(target)
                if target == RNG and inner.rand == stop:
                    inner.put(REC+0x50, 0, 2)

        for stop in (1, 2):
            guest = ChangedWidth(self.code, (0, 1, 17, 0))
            with self.assertRaisesRegex(ZeroDivisionError, '7'):
                guest.run()
            self.assertEqual(guest.rand, stop)

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        start = elf_slot_offset(elf, ENTRY, 916)
        self.assertEqual(list(struct.unpack_from('>229I', elf, start)), self.code)
        data, refs = payload(C/'build/src/game/generated_111670.c.o', 'func_150E4928')
        self.assertEqual(len(refs), 21)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E4928']
        self.assertEqual(len(rows), 42)
        self.assertFalse(any(int(r['offset'], 16) in refs for r in rows))

    def test_compiler_stream(self):
        flags = """
            -c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared
            -Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32
            -woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR
            -I include/libc -I src/libultra/os -I src/libultra/audio -I src/libultra/io
            -O2 -g3 -mips2 -o32
        """.split()
        name = 'func_150E4928'
        with tempfile.TemporaryDirectory(dir=C/'build') as tmp:
            obj = Path(tmp).relative_to(C)/'scatter.o'
            subprocess.run(['../ido/ido5.3_recomp/cc', *flags, '-o', obj,
                            'src/game/translation_units/111670_ground_scatter.c'], cwd=C, check=True)
            raw, refs = payload(C/obj, name)
        fitted, bindings = payload(C/'build/src/game/generated_111670.c.o', name)
        self.assertEqual(refs, bindings)
        self.assertEqual(len(raw), 916)
        self.assertEqual(raw[:4], bytes.fromhex('27bdfed8'))
        # Both loads must read incoming SP - 32, even on a minimum-only hit list.
        self.assertEqual(raw[39*4:40*4], bytes.fromhex('8fb20108'))
        self.assertEqual(fitted[40*4:41*4], bytes.fromhex('8fb20100'))
        changes = {i: (int.from_bytes(raw[i:i+4], 'big'), int.from_bytes(fitted[i:i+4], 'big'))
                   for i in range(0, 916, 4) if raw[i:i+4] != fitted[i:i+4]}
        with (C/'retail_word_patches.us.csv').open() as ledger:
            expected = {int(r['offset'], 0): (int(r['expected'], 0), int(r['replacement'], 0))
                        for r in csv.DictReader(ledger) if r['function'] == name}
        self.assertEqual(changes, expected)
        self.assertTrue(changes.keys().isdisjoint(4*i for i in
                        (120, 136, 138, 149, 150, 161, 165, 183, 189, 194, 203)))
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.code = bound_blob(raw, refs, syms)
        self.test_paths()
        self.test_changed_width()

    def test_native(self):
        source = (C/'src/game/translation_units/111670_ground_scatter.c').read_text()
        source = source[:source.index('/* Try terrain')] + source[source.index('typedef struct {'):source.index('typedef struct {\n    u16 sprite;')]
        source += """
typedef char GroundABI[__builtin_types_compatible_p(__typeof__(func_150E4928), void(u8 *)) ? 1 : -1];
typedef char HitSize[sizeof(GroundHit111670)==16 ? 1 : -1];
typedef char VertexSize[sizeof(GroundVertex111670)==16 ? 1 : -1];
static u32 records[120], offsets[12], surfaces[3]={99,100,101};
static GroundVertex111670 vertices[3];
u8 *D_800DBEF4=(u8 *)records, *D_800DBE3C=(u8 *)offsets;
s32 D_800DBEF0=2;
u8 D_800BE9C0=1;
const f32 D_800A1128=-10000;
GroundHit111670 D_800D3300[3];
static int error, calls, queries, tries, rng, mode, radius, mapped, submitted, transforms;
static s16 *slot;
static f32 (*matrix)[4];
static u8 *rec;
void func_1510F800(s32 x) { if (x!=2 || calls++) error=1; }
void func_150A44F0(s32 x,s16 *s,s32 z) {
    if (x!=1 || z || *s!=1 || calls++!=1) error=2;
    slot=s;
}
s32 func_151EF610(void) { return rng++%2 ? 43 : -31; }
s32 func_150A43E0(s32 x,s32 z,s32 count,s16 *s) {
    if (count!=1 || s!=slot || *s!=1 || calls!=2 ||
        x!=-32768+(radius ? 2*(-31%radius)-radius : 0) ||
        z!=32767+(radius ? 2*(43%radius)-radius : 0)) error=3;
    return ++queries==tries ? 3 : 0;
}
void func_1511490C(f32 m[4][4],u8 *r) {
    if (r!=rec || mapped++) error=4;
    matrix=m;
}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c) {
    if (m!=matrix || x!=transforms-8 || y!=9 || z!=-7) error=5;
    *a=x+0.25f; *b=y+0.75f; *c=z-0.75f;
    transforms++;
}
u32 func_1510F8CC(u32 x) {
    if (x!=(mode==0 ? 101u : 77u) || !mapped) error=6;
    return x & 31;
}
void func_150E4550(f32 x,f32 h,f32 z,s32 one,u32 kind,u8 *packet,s32 zero) {
    if (submitted++ || one!=1 || zero || kind!=(mode==0 ? 5u : 13u) ||
        h!=(mode==2 ? -10000.f : 511.f/256) ||
        x!=-32768+(radius ? 2*(-31%radius)-radius : 0) ||
        z!=32767+(radius ? 2*(43%radius)-radius : 0)) error=7;
    if ((packet!=0)!=(mode==0)) error=8;
    if (packet) {
        for (int i=0;i<3;i++) {
            GroundVertex111670 *v=((GroundVertex111670 **)packet)[i];
            if (v->x!=i-7 || v->y!=9 || v->z!=-7) error=9;
        }
    }
}
static int run(void) {
    rec=D_800DBEF4+160;
    *(s16 *)(rec+16)=-32768; *(s16 *)(rec+20)=32767;
    *(u32 *)(rec+64)=77; *(u16 *)(rec+88)=1;
    *(void **)(rec+36)=vertices;
    for (int i=0;i<3;i++) {
        vertices[i].x=i-8; vertices[i].y=9; vertices[i].z=-7;
        offsets[9+i]=16*i;
    }
    func_150E4928(rec+160);
    if (calls) return 10;
    for (tries=1;tries<=6;tries++) for (mode=0;mode<4;mode++)
    for (int r=0;r<4;r++) {
        calls=queries=rng=mapped=submitted=transforms=0;
        radius=r==0 ? 0 : r==1 ? 1 : r==2 ? 17 : 65535;
        *(u16 *)(rec+80)=radius;
        *(u32 **)(rec+68)=(mode==0 || mode==3) ? surfaces : 0;
        for (int i=0;i<3;i++) {
            D_800D3300[i].fixedHeight=mode>=2 ? -0x800000 : i ? 511 : -100;
            D_800D3300[i].offsets=mode==1 ? 0 : offsets+3*(i+1);
        }
        func_150E4928(rec);
        int ok=tries<=5 && mode!=3;
        if (error) return error;
        if (calls!=2 || queries!=(tries<=5 ? tries : 5) || rng!=(radius ? queries*2 : 0) ||
            mapped!=ok || submitted!=ok || transforms!=(ok && !mode ? 3 : 0)) return 11;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'ground.c', Path(temp)/'ground'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-mstackrealign', '-fno-strict-aliasing',
                       '-Wno-unused-but-set-variable', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
