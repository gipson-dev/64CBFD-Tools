"""Actor orientation. Compare unpatched IDO and native C against retail MIPS."""

import csv
import hashlib
import math
import random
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
from tools.pad_generated_object import parse_object
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_orientation_target_query import BASE, OUT, ROOT, STRIDE
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

R = Path(__file__).resolve().parents[2]
C = R / "conker"
OWNER = "src/game/generated_64120.c"
FN = "func_1503A830"
ENTRY = 0x1503A830
table = 0x80098660


def compact():
    plan = subprocess.check_output(
        [
            "make",
            "--no-print-directory",
            "-n",
            "-B",
            "-o",
            "Makefile",
            "build/" + OWNER + ".o",
        ],
        cwd=C,
        text=True,
        stderr=subprocess.PIPE,
    )
    # The same target also compiles a separate mode-angle literal owner.
    (cmd,) = [
        shlex.split(s) for s in plan.splitlines()
        if s.startswith("../ido/") and s.endswith(" " + OWNER)
    ]
    with tempfile.TemporaryDirectory(dir="/tmp") as d:
        obj = Path(d) / "angles.o"
        args = cmd[:-2] + [str(obj), OWNER]
        assert args[-3] == "-o" and not any(c.isspace() for arg in args for c in arg)
        subprocess.run(args, cwd=C, check=True)
        raw, refs = payload(obj, FN)
        sec = parse_object(obj)[1][FN]["value"]
        buf = obj.read_bytes()
    # The compiler emits the switch followed by four scalar constants.
    lo = min(k for k, a in refs.items() if a[0] == ("R_MIPS_LO16", ".rodata"))
    start = struct.unpack_from(">H", raw, lo + 2)[0]
    off = struct.unpack_from(">I", buf, 32)[0]
    stride, n, si = struct.unpack_from(">HHH", buf, 46)
    sh = [struct.unpack_from(">10I", buf, off + i * stride) for i in range(n)]
    (ro,) = [r for r in sh if buf[sh[si][4] + r[0] :].split(b"\0")[0] == b".rodata"]
    assert start + 140 <= ro[5]
    pool = buf[ro[4] + start : ro[4] + start + 140]
    jump = tuple(x - sec + ENTRY for x in struct.unpack_from(">31I", pool))
    return raw, refs, jump, pool[124:], table - start


types = (21, 24, 30, 69, 82, 84, 146, 154, 0, 1, 2, 3, 4, 130, 150)
MAT, LINK, STATE, BASIS, LIM, STATE2 = range(0x70000, 0x76000, 4096)
SIN, COS, RNG, GET, TRANS, ANGLE, PAIR = (
    0x15048A40,
    0x150489B0,
    0x150ADA20,
    0x1503195C,
    0x15043FF0,
    0x150484A0,
    0x15022024,
)


def vec(m, p, *vals):
    for i, x in enumerate(vals):
        put(m, p + i * 4, bits(x))


def fixture(seed, constants):
    r = random.Random(seed)
    pick = r.choice
    slot = pick((0, 1, 4, 16, 24))
    a = ROOT + slot * STRIDE
    t = types[seed % len(types)] if seed >= 256 else seed
    c = SimpleNamespace(
        seed=seed,
        actor=a,
        phase=(seed & 1) * 8,
        slot=slot,
        kind=t,
        link=pick(range(4)),
        pair=pick((0, 0, 1)),
        blank=r.randrange(6),
        mode=pick(range(8)),
        timer=pick([0, 0, 0, 1, 2, 5, 29, 30, 31, 173, 174, 175, 65535]),
    )
    m = {STACK + i: (i * 13 + seed) & 255 for i in range(-384, 128)}
    m.update(dict.fromkeys(range(a, a + STRIDE), 0))
    for i in range(124, 140):
        m[table + i] = constants[i - 124]
    m[a + 4] = t
    put(m, a + 0x1D4, MAT if seed % 71 else 0)
    put(m, 0x800BE9E4, pick((1, 2, 3, 4)))
    m[0x800BE9C0] = pick(range(4))
    put(m, 0x800D1C90 + t * 4, LIM if seed % 19 else 0)
    for j in range(4):
        m[LIM + 0x2C + j] = r.getrandbits(8)
        m[a + 0x284 + j] = r.getrandbits(8)
        put(
            m,
            a + 0x27A + 2 * j,
            pick((0, 0, 1, -1, 8, 20, -20, r.randint(-32768, 32767))),
            2,
        )
    m[a + 0x276] = c.mode
    put(m, a + 0x282, c.timer, 2)
    put(
        m,
        a + 0x278,
        pick([0, 1, 2, 3, 0, 30] if c.mode == 3 else [0, 0, 1, 0xFFFF, 0xF9]),
        2,
    )
    put(m, a + 0x84, pick([38, 38, 0]), 2)
    m[a + 0x2FB] = pick([0, 0, 4])
    put(m, a + 0x31C, STATE2)
    m[STATE2 + 0x78] = pick([42, 0])
    put(m, LINK + 0x48, STATE if c.link >= 2 else 0)
    put(m, STATE + 0x3E8 + 4 * m[0x800BE9C0], BASIS if c.link == 3 else 0)
    for i in (0, 1, 2, 3, 12, 13, 29, 30):
        vec(m, MAT + 64 * i, *(r.randint(-24, 24) * 0.125 for _ in range(16)))
    vec(m, OUT, 1, 2, 3)
    vec(m, 0x800C3FD0, *([-99999.0] * 3 if c.blank == 0 else [1.0, -4.0, 2.0]))
    m[0x800C3FDC] = int(c.blank == 1)
    vec(
        m,
        0x800C3FE0,
        pick([45.0, -45.0, -77.0, 0.0, 90.0]),
        pick([-30.0, 34.0, 0.0, 12.0]),
    )
    c.ret = [pick([0.0, 0.1, 0.7, 3.0, 4.0, 6.0]) for i in range(2)]
    c.override = [
        pick([0.0, -60.0, -45.0, -12.0, 15.0, 30.0, 45.0, 70.0]) for i in range(4)
    ]
    return c, m


class Oracle(FactoryOracle):
    def execute(self, w):
        if w >> 21 == 0x230 and (w & 63) in (4, 7):
            src = self.f[w >> 11 & 31]
            self.f[w >> 6 & 31] = (
                src ^ 0x80000000 if (w & 63) == 7 else bits(math.sqrt(floating(src)))
            )
            return
        super().execute(w)

    def record_call(self, t):
        a = tuple(
            self.arguments(
                {BASE: 7, SIN: 1, COS: 1, RNG: 0, GET: 3, TRANS: 2, ANGLE: 0, PAIR: 4}[
                    t
                ]
            )
        )
        if t == ANGLE:
            a = (self.f[12], self.f[14])
        if t == PAIR:
            assert a[1] + 8 == a[0] and a[2:] == (self.case.slot, 0)
            a = (read(self.memory, a[0]), read(self.memory, a[1]), *a[2:])
        self.calls.append((t, a))

    def hook(self, t):
        c = self.case
        m = self.memory
        a = self.calls[-1][1]
        v = 0xDEADBEEF
        f = -1.0
        if t == BASE:
            if c.blank > 1:
                vec(m, OUT, 2.25, 5.0, -1.25)
        if t == SIN or t == COS:
            assert a[0] < 256
            f = (math.sin if t == SIN else math.cos)(a[0] * math.pi / 128.0)
        if t == GET:
            v = LINK if c.link else 0
        if t == TRANS:
            assert a == (OUT, BASIS + 128)
            vec(m, OUT, 9.0, 2.25, -3.0)
        if t == RNG:
            v = (0x80FFFFFF + c.seed) & 0xFFFFFFFF
        if t == ANGLE:
            f = c.ret[sum(x[0] == ANGLE for x in self.calls) - 1]
        if t == PAIR:
            v = c.pair
            if v:
                vec(m, self.r[4], *c.override[:2])
                vec(m, self.r[5], *c.override[2:])
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xABC00000 + j
        self.r[2] = v
        self.f[:20] = [0xBF800000] * 20
        self.f[0] = bits(f)
        self.hi = self.lo = 0xDEADCCCC


def run(code, c, m):
    w, t = code
    m = m.copy()
    for i, p in enumerate(t):
        put(m, table + 4 * i, p)
    q = Oracle(w, m, c, entry=ENTRY, s={}, arguments=(c.actor, 0, 0, 0))
    q.run()
    return q


class ActorOrientationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        image = (C / "build/conker.us.elf").read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(image) if n}
        cls.rom = (C / "conker.us.bin").read_bytes()[0x67CE0:0x68BB8]
        cls.truth = struct.unpack(">950I", cls.rom)
        off = elf_slot_offset(image, table, 140)
        cls.jump = struct.unpack_from(">31I", image, off)
        cls.constants = image[off + 124 : off + 140]
        raw, refs, jumps, constants, base = compact()
        cls.raw = raw
        cls.refs = refs
        cls.words = tuple(bound_blob(raw, refs, {**cls.symbols, ".rodata": base}))
        cls.jumps = jumps
        cls.compiled_constants = constants

    def test_object_and_pool(self):
        self.assertEqual(self.jumps, self.jump)
        self.assertEqual(self.constants, self.compiled_constants)
        self.assertEqual(self.constants.hex(), "3eb56ad63e71e3c8c7c34f8042652ee0")
        self.assertEqual(len(self.words), 950)
        self.assertEqual(self.words[0], 0x27BDFF08)
        self.assertEqual(
            [x for x in self.words if x >> 26 == 3],
            [x for x in self.truth if x >> 26 == 3],
        )
        padded = payload(C / ("build/" + OWNER + ".o"), FN)
        self.assertEqual(tuple(bound_blob(*padded, self.symbols)), self.truth)
        with (C / "retail_word_patches.us.csv").open(newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["function"] == FN]
        # Pin the original and timer-first IDO schedules independently.
        counts = {
            "eb85eb130abccb23a9daf51ac81f773a83a87be40093ecac20dd38cbe6004bd6": 478,
            "26882c0f666af5339b2672865a0ab2e5b271629adb90aba66cc214c8e89de96c": 470,
            "b8b8868e94e9d2864ba1861bd0f1fcc79249c729e443ddaca300d2f4f1cc89d0": 466,
        }
        self.assertEqual(len(rows), counts[hashlib.sha256(self.raw).hexdigest()])
        code, bindings = padded
        changed = [
            i for i in range(0, len(code), 4)
            if code[i:i+4] != self.raw[i:i+4] or bindings.get(i) != self.refs.get(i)
        ]
        self.assertEqual([int(row["offset"], 16) for row in rows], changed)
        for row in rows:
            k = int(row["offset"], 16)
            self.assertEqual(
                int(row["expected"], 16), struct.unpack_from(">I", self.raw, k)[0]
            )
            self.assertEqual(
                row["expected_relocations"],
                ":".join(self.refs[k][0]) if k in self.refs else "-",
            )

    def test_unpatched_mips(self):
        for seed in range(768):
            c, m = fixture(seed, self.constants)
            a = run((self.truth, self.jump), c, m)
            b = run((self.words, self.jumps), c, m)
            self.assertEqual(a.calls, b.calls, seed)
            self.assertFalse(
                any(
                    a.memory.get(k) != b.memory.get(k)
                    for k in a.memory.keys() | b.memory.keys()
                    if not STACK - 400 < k < STACK + 128
                ),
                seed,
            )

    def test_native(self):
        source = (C / OWNER).read_text()
        start = source.rindex("extern s32 D_800BE9E4;", 0, source.index("#define LIMIT_ANGLE_1503A830"))
        body = (
            source[start : source.index("#undef A830_OFFSETS3", start)]
            + "#undef A830_OFFSETS3\n"
        )
        native(body, 512, self.truth, self.jump, self.constants)


PRE = r"""
#include <ultra64.h>
#include "structs.h"
u8 D_800CC2D0[25*0x32C] __attribute__((aligned(8)));
u8 D_800BE9C0, D_800C3FDC;
s32 D_800BE9E4;
f32 D_800986DC=45.f/127, D_800986E0=30.f/127, D_800986E4=-99999.f, D_800986E8=57.2957763671875f;
f32 D_800C3FD0[3],D_800C3FE8[3],D_800C3FE0,D_800C3FE4;
__asm__(".globl D_800C3FEC\n.set D_800C3FEC,D_800C3FE8 + 4\n.globl D_800C3FF0\n.set D_800C3FF0,D_800C3FE8 + 8");
s8 *D_800D1C90[256];
static s8 lim[48];
static u8 linkObj[80] __attribute__((aligned(4))),stateObj[1024] __attribute__((aligned(4))),state2[128];
static struct113 basisMat[3];
static f32 mats[31][4][4];
static u8 *current;
static int at, err, nr;
static const u32 *row;
static f32 val(u32 x){union{u32 i;f32 f;}u={.i=x};return u.f;}
static u32 word(f32 x){union{u32 i;f32 f;}u={.f=x};return u.i;}
static u32 next(void){return row[at++];}
static void check(u32 x){if(next()!=x)err=1;}
static void point(f32 x,f32 y,f32 z){D_800C3FE8[0]=x;D_800C3FE8[1]=y;D_800C3FE8[2]=z;}
void func_150379DC(f32 *p,s32 src,s32 b,s32 slot,f32 angle,s32 pref,s32 mode){
    check(0x150379dc);check(p==D_800C3FE8?0x800c3fe8:0);check(src);check(b);check(slot);check(word(angle));check(pref);check(mode);
    if(row[2]>1)point(2.25f,5.f,-1.25f);
}
f32 func_15048A40(ARG n){check(0x15048a40);check(n);return val(next());}
f32 func_150489B0(ARG n){check(0x150489b0);check(n);return val(next());}
s32 func_150ADA20(void){check(0x150ada20);return 0x80ffffffU+nr;}
s32 func_1503195C(u8 *a,s32 key,u32 n){
    check(0x1503195c);check(a==current?0x800cc2d0+0x32c*row[0]:0);check(key);check(n);
    return row[1]?(s32)linkObj:0;
}
void func_15043FF0(vertex *p,struct113 *m){
    check(0x15043ff0);check((void*)p==(void*)D_800C3FE8?0x800c3fe8:0);check(m==basisMat+2?0x73080:0);
    point(9,2.25f,-3);
}
f32 func_150484A0(f32 x,f32 y){check(0x150484a0);check(word(x));check(word(y));return val(next());}
s32 func_15022024(f32 *yaw,f32 *pitch,s32 slot,s32 group){
    check(0x15022024);check(word(yaw[0]));check(word(pitch[0]));check(slot);check(group);
    if(row[3]){yaw[0]=val(row[4]);yaw[1]=val(row[5]);pitch[0]=val(row[6]);pitch[1]=val(row[7]);}
    return row[3];
}
f32 sqrtf(f32 x){f32 y;__asm__("sqrtss %1,%0":"=x"(y):"x"(x));return y;}
"""
POST = r"""
static int run(void){
    for(nr=0;nr<N;nr++){
        row=cases[nr];at=8;
        u8 *a=current=D_800CC2D0+row[0]*0x32c;
        a[4]=next(); a[0x2fb]=next();*(u16*)(a+0x84)=next();
        *(void**)(a+0x1d4)=next()?mats:0;*(void**)(a+0x31c)=state2;
        state2[0x78]=next();D_800BE9C0=next();D_800BE9E4=next();
        *(void**)(linkObj+0x48)=row[1]>=2?stateObj:0;
        *(void**)(stateObj+0x3e8+4*D_800BE9C0)=row[1]==3?basisMat:0;
        D_800D1C90[a[4]]=next()?lim:0;
        for(int j=0;j<4;j++)lim[44+j]=next();
        for(int j=0;j<3;j++)D_800C3FD0[j]=val(next());
        point(1,2,3);D_800C3FDC=next();D_800C3FE0=val(next());D_800C3FE4=val(next());
        a[0x276]=next();
        for(int j=0x278;j<0x284;j+=2)*(u16*)(a+j)=next();
        for(int j=0x284;j<0x288;j++)a[j]=next();
        int m=next(),p=next();
        for(int k=0;k<2;k++)for(int i=0;i<4;i++)for(int j=0;j<4;j++)mats[k?p:m][i][j]=val(next());
        func_1503A830((void*)a);
        if(err)return 1;
        check(a[0x276]);
        for(int j=0x278;j<0x284;j+=2)check(*(u16*)(a+j));
        for(int j=0x284;j<0x288;j++)check(a[j]);
        if(err)return 2;
        check(D_800C3FDC);
        for(int j=0;j<3;j++)check(word(D_800C3FE8[j]));
        for(int i=0;i<4;i++)for(int j=0;j<4;j++)check(word(mats[m][i][j]));
        if(err)return 3;
    }
    return 0;
}
"""


def values(seed, truth, jump, constants):
    c, m = fixture(seed, constants)
    a = c.actor
    q = run((truth, jump), c, m)

    def actor(m):
        return [
            m[a + 0x276],
            *[read(m, a + j, 2) for j in range(0x278, 0x284, 2)],
            *[m[a + j] for j in range(0x284, 0x288)],
        ]

    def mat(m, i):
        return [read(m, MAT + 64 * i + j * 4) for j in range(16)]

    idx = {21: 3, 24: 2, 30: 2, 69: 3, 82: 0, 84: 29, 146: 3, 154: 13}.get(c.kind, 12)
    p = read(m, a + 0x278, 2) if c.mode == 3 else idx
    row = [
        c.slot,
        c.link,
        c.blank,
        c.pair,
        *map(bits, c.override),
        c.kind,
        m[a + 0x2FB],
        read(m, a + 0x84, 2),
        read(m, a + 0x1D4),
        m[STATE2 + 0x78],
        m[0x800BE9C0],
        read(m, 0x800BE9E4),
        read(m, 0x800D1C90 + c.kind * 4),
        *[m[LIM + 44 + j] for j in range(4)],
        *[read(m, 0x800C3FD0 + 4 * j) for j in range(3)],
        m[0x800C3FDC],
        read(m, 0x800C3FE0),
        read(m, 0x800C3FE4),
        *actor(m),
        idx,
        p,
        *mat(m, idx),
        *mat(m, p),
    ]
    i = 0
    for t, args in q.calls:
        row.extend((t, *args))
        if t in (SIN, COS):
            row.append(
                bits((math.sin if t == SIN else math.cos)(args[0] * math.pi / 128.0))
            )
        if t == ANGLE:
            row.append(bits(c.ret[i]))
            i += 1
    m = q.memory
    row.extend(
        [
            *actor(m),
            m[0x800C3FDC],
            *[read(m, OUT + 4 * j) for j in range(3)],
            *mat(m, idx),
        ]
    )
    assert len(row) <= 144
    return "{" + ",".join(map(str, row)) + "}"


def native(body, n, truth, jump, constants):
    pre = PRE.replace("ARG n", "u8 n" if "func_15048A40(u8)" in body else "s32 n")
    source = (
        pre
        + body
        + "\n#define N "
        + str(n)
        + "\nstatic const u32 cases[N][144]={\n"
        + ",\n".join((values(i, truth, jump, constants) for i in range(n)))
        + "\n};\n"
        + POST
        + START.replace(
            "void _start", "__attribute__((force_align_arg_pointer)) void _start"
        )
    )
    with tempfile.TemporaryDirectory(dir="/tmp") as w:
        p = Path(w) / "native.c"
        p.write_text(source)
        exe = p.with_suffix("")
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wno-unused-variable",
                str(p),
                "-o",
                str(exe),
            ]
            sub = subprocess.run(cmd, cwd=R, capture_output=True, text=True)
            assert not sub.returncode, sub.stderr[:750]
            result = subprocess.run([exe], timeout=12)
            assert result.returncode == 0
