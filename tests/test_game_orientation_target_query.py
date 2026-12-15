"""Orientation point selection at 0x150379DC, with retail caller and native checks."""

import csv
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tools.experiments.game_actor_state_tick_integration import (
    elf_slot_offset,
    symbol_rows,
)
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

PROJECT = Path(__file__).resolve().parents[2] / "conker"
ROM = PROJECT / "conker.us.bin"
OWNER, NAME = "src/game/generated_64120.c", "func_150379DC"
ENTRY = 0x150380C0
PRIMARY, HELPER = 0x15037880, 0x15037698
ROOT, FLAGS = 0x800CC2D0, 0x800C35EA
OUT = 0x800C3FE8
STRIDE = 0x32C
SENTINEL = bits(-99999.0)


def compile_owner():
    plan = subprocess.check_output(
        ["make", "--no-print-directory", "-n", "-B", "-o", "Makefile", "build/" + OWNER + ".o"],
        cwd=PROJECT,
        text=True,
        stderr=subprocess.PIPE,
    )
    (cmd,) = [shlex.split(line) for line in plan.splitlines() if line.startswith("../ido/")]
    with tempfile.TemporaryDirectory(dir=PROJECT / "build") as work:
        obj = Path(work).relative_to(PROJECT) / "query.o"
        cmd = cmd[: cmd.index("-o")] + ["-o", str(obj), OWNER]
        assert not any(c.isspace() for arg in cmd for c in arg)
        subprocess.run(cmd, cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


BASE = 0x150379DC
TYPES = (10, 21, 22, 23, 19, 20, 25, 72)
LINK, LOOKUP, MATRIX, POST = 0x150319CC, 0x15083E90, 0x15043FF0, 0x1507E9E8
ARG = {PRIMARY: 2, LINK: 2, LOOKUP: 1, MATRIX: 2, HELPER: 10, ENTRY: 11, POST: 2}
DESC, LINKED, STATE, MAT, OBJ, TAB, LIST = range(0xA0000, 0xA7000, 0x1000)


def init(seed):
    """Build 32 query scenarios across table starts, list types and stack phases."""
    k = seed % 32
    slot = 0 if k < 14 else seed % 4
    c = SimpleNamespace(phase=8 * (seed // 32 % 2), seed=seed, k=k, slot=slot)
    m = {STACK + i: (i * 13 + seed) & 255 for i in range(-512, 320)}
    for p, n in ((OUT, 12), (0x800C3FD0, 12), (0x800DCE50, 832), (LIST, 768), (ROOT + slot * STRIDE, STRIDE)):
        m.update(dict.fromkeys(range(p, p + n), 0))

    def vec(p, x, y, z):
        for j, v in enumerate((x, y, z)):
            put(m, p + j * 4, bits(v))

    vec(0x80098630, -99999.0, 1600000000.0, 250000.0)
    for j, v in enumerate(TYPES):
        put(m, 0x800843E0 + 4 * j, v)
    m[FLAGS] = int(k == 0)
    m[FLAGS + 1] = int(k == 1)
    actor = ROOT + slot * STRIDE
    vec(actor + 20, -3.75, 10.0, -3.0)
    if k in (2, 3, 4):
        put(m, actor + 0x318, DESC)
        put(m, DESC + 44, 0x100 if k != 4 else 0)
        put(m, DESC + 0x73C, int(k != 3), 2)
        vec(DESC + 0x740, 41.0, 42.0, 43.0)
    if 6 <= k <= 13:
        put(m, actor + 0x84, 129, 2)
        put(m, LINKED + 0x48, STATE if k != 7 else 0)
        m[STATE + 0x3F6] = int(k != 8)
        m[0x800BE9C0] = seed % 2
        m[LINKED] = 7
        put(m, STATE + 0x3E8 + 4 * (seed % 2), MAT if k != 9 else 0)
        m[OBJ + 5] = 5 if k == 11 else 3
        vec(OBJ + 20, -5.0, 6.0, 7.0)
    n = 3 if k in (15, 16, 17, 18, 19, 20, 26, 27, 28, 29, 30, 31) else 0
    put(m, 0x800C6654, n)
    put(m, 0x800C6650, TAB)
    put(m, 0x80084400, seed // 32 % 5)
    for i in range(n):
        p = TAB + i * 20
        for off, v in enumerate(
            (
                3 + i * 3,
                12,
                -3,
                int(k == 18 and seed < 256),
                0,
                0,
                0,
                -3 if k == 19 else 40,
                -3 if k == 20 else -40,
                0 if k == 16 else (-2 if k == 17 else i + 2),
            )
        ):
            put(m, p + 2 * off, v & 65535, 2)
        put(m, p + 8, 0xFFFFFFFF if seed % 2 else (36 if seed >= 256 else 8000))
    if k >= 21:
        t = TYPES[(seed // 32 + seed // 256) % 8]
        put(m, 0x800DCE50 + 416 * (seed % 2) + 4 * t, LIST)
        put(m, LIST + 8, LIST + 256)
        for i in (0, 1):
            p = LIST + 256 * i
            put(m, p + 0x66, int(k in (22, 26) or i == 1 and k == 28), 2)
            vec(p + 0x38, 3.0 - i * 3, 9.0, -4.0)
            vec(p + 0x98, 500.0 if k == 25 else 4.0 - i * 4, 10.0, -1.0)
    for j, v in enumerate((bits(90.0), 255, seed % 4)):
        put(m, STACK + c.phase + 16 + 4 * j, v)
    return c, m


class Check(FactoryOracle):
    """Record complete outgoing argument packets and poison volatile registers."""

    def __init__(self, body, c, m):
        super().__init__(body, dict(m), c, entry=BASE, s={}, arguments=(OUT, 12, 0, c.slot))

    def record_call(self, t):
        if t == BASE:
            self.forwarded = tuple(self.arguments(7))
            return
        a = list(self.arguments(ARG[t]))
        if t == ENTRY:
            a[6] = read(self.memory, a[6])
        if t == MATRIX:
            a[0] = "temporary"
        self.calls.append((t, tuple(a)))

    def hook(self, t):
        a = list(self.arguments(ARG[t]))
        c = self.case
        k = c.k
        v = 0
        if t == PRIMARY:
            v = int(k == 5)
        elif t == LINK:
            v = 0 if k == 6 else LINKED
        elif t == LOOKUP:
            v = 0 if k == 10 else OBJ
        elif t == MATRIX:
            for j in range(3):
                put(self.memory, a[0] + j * 4, bits(18.0 + j))
        elif t == ENTRY:
            v = 4 if k in (14, 23, 24, 27, 30, 31) else 0
            if v and k != 23:
                put(self.memory, a[6], bits(3.0 if k in (24, 30) else 2000.0))
        elif t == HELPER:
            v = int(k != 13 and (len(self.calls) + c.seed // 32) % 4 != 0)
            if v:
                for j, word in enumerate(a[3:6]):
                    put(self.memory, a[6] + 4 * j, word)
        else:
            assert t == POST
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xA5000000 + i
        self.f[:20] = [0xA5000000 + i for i in range(20)]
        self.r[2] = v


def expected(c, source=12, basis=0, preferred=255, mode=None):
    """Model the fixture in coordinates, independent of object offsets and instruction order."""
    mode = c.seed % 4 if mode is None else mode
    k, group = c.k, c.seed // 32
    actor = ROOT + c.slot * STRIDE
    cursor = group % 5
    out = (SENTINEL,) * 3
    calls = []
    limit = bits(90.0)

    def accept(point):
        nonlocal out
        coords = tuple(map(bits, point))
        calls.append((HELPER, (c.slot, source, basis, *coords, OUT, limit, 0, mode)))
        if k == 13 or (len(calls) + group) % 4 == 0:
            return False
        out = coords
        return True

    if k in (0, 1):
        return out, cursor, calls
    if k == 2:
        return tuple(map(bits, (41.0, 42.0, 43.0))), cursor, calls
    calls.append((PRIMARY, (c.slot, OUT)))
    if k == 5:
        return out, cursor, calls
    if 6 <= k <= 13:
        calls.append((LINK, (31, actor)))
        if k >= 10:
            calls.append((LOOKUP, (7,)))
            if k == 11 and accept((-5.0, 6.0, 7.0)):
                return out, cursor, calls
            if k in (12, 13):
                calls.append((MATRIX, ("temporary", MAT)))
                if accept((18.0, 19.0, 20.0)):
                    return out, cursor, calls

    calls.append((ENTRY, (OUT, source, basis, c.slot, limit, preferred, bits(1600000000.0), 0, 0, 0, mode)))
    action = 4 if k in (14, 24, 27, 30, 31) else 0
    distance = (3 if k in (24, 30) else 2000) if action else 1600000000
    count = 3 if 15 <= k <= 20 or k >= 26 else 0
    if cursor >= count:
        cursor = 0
    # A matching boundary is excluded. The second set of small radii is below even the nearest point.
    for index in [(cursor + n) % count for n in range(count)]:
        if k in (19, 20) or (k == 18 and group < 8) or (k % 2 == 0 and group >= 8):
            continue
        x = 3 + index * 3
        squared = (x + 3) ** 2 + 4
        if squared < distance and accept((x, 62, -3)):
            cursor, distance = index, squared
            action = {16: 0, 17: -2}.get(k, index + 2)

    if k >= 21:
        special = TYPES[(group + group // 8) % 8] in (25, 72)
        for index in (0, 1):
            if special and (k in (22, 26) or (index and k == 28)):
                continue
            point = (3 - 3 * index, 9, -4) if special else (500 if k == 25 else 4 - 4 * index, 10, -1)
            squared = sum((x - y) ** 2 for x, y in zip(point, (-3, 10, -3)))
            if squared < min(distance, 250000) and accept(point):
                distance, action = squared, 0
    if action:
        calls.append((POST, (actor, (action - 1) & 0xFFFFFFFF)))
    return out, cursor, calls


def observed(m):
    return tuple(read(m.memory, OUT + j * 4) for j in range(3)), read(m.memory, 0x80084400), m.calls


class OrientationQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.image = (PROJECT / "build/conker.us.elf").read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.retail = struct.unpack_from(">441I", cls.rom, 0x64E8C)
        cls.raw = compile_owner()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))

    def test_guarded_owner(self):
        off = elf_slot_offset(self.image, BASE, 1764)
        self.assertEqual(self.image[off : off + 1764], self.rom[0x64E8C:0x65570])
        padded = payload(PROJECT / ("build/" + OWNER + ".o"), NAME)
        self.assertEqual(tuple(bound_blob(*padded, self.symbols)), self.retail)
        self.assertEqual((len(self.words), len(self.raw[1]), len(padded[1])), (436, 38, 46))
        self.assertEqual(self.words[0], self.retail[0])
        self.assertEqual(self.words[0], 0x27BDFEB0)
        self.assertEqual([w for w in self.words if w >> 26 == 3], [w for w in self.retail if w >> 26 == 3])
        with (PROJECT / "retail_word_patches.us.csv").open(newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["function"] == NAME]
        self.assertEqual(len(rows), 150)
        self.assertEqual(
            [int(r["offset"], 16) // 4 for r in rows if r["insert_after"]], [77, 265, 326, 418, 419]
        )
        self.assertTrue(all(r["omit"] == "false" for r in rows))
        raw = struct.unpack(">436I", self.raw[0])
        for r in rows:
            pos = int(r["offset"], 16)
            self.assertEqual(int(r["expected"], 16), raw[pos // 4])
            ref = self.raw[1].get(pos)
            self.assertEqual(r["expected_relocations"], ":".join(ref[0]) if ref else "-")

    def test_guest_selection(self):
        seen, providers = set(), set()
        for seed in range(512):
            c, initial = init(seed)
            result = expected(c)
            for w in (self.words, self.retail):
                m = Check(w, c, initial)
                m.run()
                self.assertEqual(observed(m), result, seed)
                self.assertEqual([read(m.memory, 0x800C3FD0 + 4 * i) for i in range(3)], [SENTINEL] * 3)
                changed = {
                    p
                    for p, v in m.memory.items()
                    if initial.get(p) != v and not STACK - 512 <= p < STACK + 320
                }
                self.assertFalse(
                    changed
                    - set(range(OUT, OUT + 12))
                    - set(range(0x800C3FD0, 0x800C3FDC))
                    - set(range(0x80084400, 0x80084404))
                )
                if w is self.retail:
                    seen.update(m.visits)
                    providers.update(t for t, _ in m.calls)
        self.assertEqual(providers, set(ARG))
        self.assertEqual([i for i in range(441) if BASE + i * 4 not in seen], [72, 330])

    def test_original_call_windows(self):
        for pc, stop, committed in ((0x15036E78, 0x15036EB4, True), (0x1503A98C, 0x1503A9D0, False)):
            size = stop - pc
            pos = pc - 0x15000000 + 0x2D4B0
            window = self.rom[pos : pos + size]
            off = elf_slot_offset(self.image, pc, size)
            self.assertEqual(window == self.image[off : off + size], committed)
            code = struct.unpack(">%dI" % (size // 4), window)
            for seed in range(64):
                c, initial = init(seed)
                source, basis, preferred = (12, 0, 255) if committed else (5, 5, 19)
                m = Check.__new__(Check)
                linked = dict(zip(range(BASE, BASE + 1764, 4), self.retail))
                linked[stop] = 0
                FactoryOracle.__init__(
                    m, code, initial, c, entry=pc, s={}, arguments=(0, source, 0, 0), connected=linked
                )
                m.r[3], m.r[11], m.r[9] = source, c.slot, preferred
                m.r[16] = ROOT + STRIDE * c.slot
                m.code = WindowCode(m.code, m)
                m.code.ends = {stop}
                with self.assertRaises(WindowBoundary):
                    m.run()
                self.assertEqual(m.forwarded, (OUT, source, basis, c.slot, bits(90.0), preferred, 0))
                self.assertEqual(observed(m), expected(c, source, basis, preferred, 0))

    def test_negative_controls(self):
        # Sentinel output, descriptor, angular limit, cached record, post action, and list coordinates.
        for index in (26, 66, 162, 274, 404, 337):
            altered = list(self.retail)
            altered[index] = 0
            for seed in range(64):
                c, initial = init(seed)
                m = Check(altered, c, initial)
                m.run()
                if observed(m) != expected(c):
                    break
            else:
                self.fail(index)

    def test_native_32(self):
        source = (PROJECT / OWNER).read_text()
        query = source[source.index("extern f32 D_80098630") : source.index("#define QUERY_ACTOR")]
        rows = []
        for seed in range(512):
            c, _ = init(seed)
            out, cursor, calls = expected(c)
            sequence = [address for address, _ in calls]
            post = calls[-1][1][1] if sequence and sequence[-1] == POST else 0
            coords = [v for t, args in calls if t == HELPER for v in args[3:6]]
            values = [*out, cursor, post, len(sequence), *sequence, *coords]
            self.assertLessEqual(len(values), 32)
            rows.append("{" + ",".join(str(v) for v in values) + "}")
        cases = "\nstatic const u32 cases[][32] = {\n" + ",\n".join(rows) + "\n};\n"
        text = (
            PRELUDE
            + query
            + cases
            + NATIVE
            + START.replace("void _start", "__attribute__((force_align_arg_pointer)) void _start")
        )
        with tempfile.TemporaryDirectory() as work:
            src = Path(work) / "orientation.c"
            src.write_text(text)
            for opt in ("-O0", "-O2"):
                exe = src.with_suffix("")
                cmd = native_command(opt) + ["-fno-strict-aliasing", str(src), "-o", str(exe)]
                result = subprocess.run(cmd, cwd=PROJECT.parent, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1200])
                subprocess.run([exe], check=True, timeout=20)


PRELUDE = r"""
#include <ultra64.h>
#include "structs.h"
u8 D_800CC2D0[4*0x32C] __attribute__((aligned(4)));
u8 D_800C35EA[2];
f32 D_800C3FD0[3];
s32 func_15037880(s32, f32 *);
s32 func_15037698(s32, s32, s32, f32, f32, f32, f32 *, f32, s32, s32);
"""

NATIVE = r"""
f32 D_80098630 = -99999.f, D_80098634 = 1600000000.f, D_80098638 = 250000.f;
u8 D_800BE9C0;
u32 D_80084400, D_800C6654;
static QueryPoint150379DC records[3];
QueryPoint150379DC *D_800C6650 = records;
QueryTypes150379DC D_800843E0 = {{10,21,22,23,19,20,25,72}};
u8 D_800DCE50[832] __attribute__((aligned(4)));
__asm__(".globl D_800DD190\n.set D_800DD190, D_800DCE50 + 832");
static u8 descriptor[0x750], link[80], state[1024], obj[32], nodes[512] __attribute__((aligned(4)));
static struct113 matrix;
static f32 out[3];
static const u32 *row;
static int seed, k, slot, calls, points, error;
static u8 *actor;
static u32 word(f32 x) { union { f32 f; u32 u; } v={.f=x}; return v.u; }
static void check(u32 address) {
    if ((u32)calls >= row[5] || row[6+calls] != address) error=1;
    ++calls;
}
s32 func_15037880(s32 n,f32 *p) {
    check(0x15037880);
    if (n!=slot || p!=out) error=1;
    return k==5;
}
s32 func_150319CC(s32 n,u8 *p) {
    check(0x150319CC);
    if (n!=31 || p!=actor) error=1;
    return k==6 ? 0 : (s32)link;
}
u8 *func_15083E90(u8 n) {
    check(0x15083E90);
    if (n!=7) error=1;
    return k==10 ? 0 : obj;
}
void func_15043FF0(vertex *point,struct113 *m) {
    check(0x15043FF0);
    if (m!=&matrix) error=1;
    point->x=18; point->y=19; point->z=20;
}
s32 func_15037698(s32 n,s32 source,s32 basis,f32 x,f32 y,f32 z,
                  f32 *p,f32 limit,s32 bypass,s32 mode) {
    const u32 *v=row+6+row[5]+3*points++;
    check(0x15037698);
    if (n!=slot || source!=12 || basis || p!=out || limit!=90.f || bypass || mode!=seed%4 ||
        v+3>row+32 || word(x)!=v[0] || word(y)!=v[1] || word(z)!=v[2]) error=1;
    if (k==13 || (calls+seed/32)%4==0) return 0;
    out[0]=x; out[1]=y; out[2]=z;
    return 1;
}
s32 func_150380C0(f32 *p,s32 source,s32 basis,s32 n,f32 limit,s32 preferred,
                  f32 *distance,s32 bypass,s32 filter,s32 wide,s32 mode) {
    check(0x150380C0);
    if (n!=slot || p!=out || source!=12 || basis || limit!=90.f || preferred!=255 ||
        bypass || filter || wide || mode!=seed%4 || *distance!=1600000000.f) error=1;
    if (k==23) return 4;
    if (k!=14 && k!=24 && k!=27 && k!=30 && k!=31) return 0;
    *distance=(k==24 || k==30) ? 3.f : 2000.f;
    return 4;
}
void func_1507E9E8(s32 p,s32 id) {
    check(0x1507E9E8);
    if (p!=(s32)actor || (u32)id!=row[4]) error=1;
}
static void vec(u8 *p,f32 x,f32 y,f32 z) {
    f32 *v=(f32 *)p; v[0]=x; v[1]=y; v[2]=z;
}
static int run(void) {
    for (seed=0;seed<512;seed++) {
        int i;
        k=seed%32; row=cases[seed]; slot=k<14?0:seed%4;
        actor=D_800CC2D0+slot*0x32C;
        calls=points=error=0;
        D_800C35EA[0]=k==0; D_800C35EA[1]=k==1;
        vec(actor+20,-3.75f,10,-3);
        *(u8 **)(actor+0x318)=(k>=2 && k<=4)?descriptor:0;
        *(s32 *)(descriptor+44)=k==4?0:0x100;
        *(s16 *)(descriptor+0x73C)=k!=3;
        vec(descriptor+0x740,41,42,43);
        *(u16 *)(actor+0x84)=(k>=6 && k<=13)?129:0;
        *(u8 **)(link+0x48)=k==7?0:state;
        state[0x3F6]=k!=8; link[0]=7; D_800BE9C0=seed%2;
        ((struct113 **)(state+0x3E8))[seed%2]=k==9?0:&matrix;
        obj[5]=k==11?5:3; vec(obj+20,-5,6,7);
        D_800C6654=((k>=15 && k<=20) || k>=26)?3:0;
        D_80084400=seed/32%5;
        for (i=0;i<3;i++) {
            QueryPoint150379DC *r=records+i;
            r->x=3+i*3; r->y=12; r->z=-3; r->disabled=k==18 && seed<256;
            r->radiusSquared=seed%2?0xFFFFFFFFu:(seed>=256?36u:8000u);
            r->upper=k==19?-3:40; r->lower=k==20?-3:-40;
            r->actionIndex=k==16?0:(k==17?-2:i+2);
        }
        for (i=0;i<832;i++) D_800DCE50[i]=0;
        if (k>=21) {
            int type=D_800843E0.category[(seed/32+seed/256)%8];
            ((u8 **)D_800DCE50)[104*(seed%2)+type]=nodes;
            *(u8 **)(nodes+8)=nodes+256;
            for (i=0;i<2;i++) {
                u8 *p=nodes+256*i;
                *(u16 *)(p+0x66)=k==22 || k==26 || (i && k==28);
                vec(p+0x38,3-i*3,9,-4);
                vec(p+0x98,k==25?500:4-i*4,10,-1);
            }
        }
        for (i=0;i<3;i++) out[i]=D_800C3FD0[i]=0;
        func_150379DC(out,12,0,slot,90.f,255,seed%4);
        if (error || (u32)calls!=row[5] || D_80084400!=row[3]) return 1;
        for (i=0;i<3;i++) if (word(out[i])!=row[i] || D_800C3FD0[i]!=-99999.f) return 2;
    }
    return 0;
}
"""
