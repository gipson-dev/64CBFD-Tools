"""Two-triangle vertex colors, matrices and lighting at 0x150368C4."""
import csv
import itertools
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tools.tests import test_game_animation_vertex as vertex

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

PROJECT = Path(__file__).resolve().parents[2] / 'conker'
ROM = PROJECT / 'conker.us.bin'
OWNER, NAME = 'src/game/generated_63A20.c', 'func_150368C4'
ENTRY = 0x150368C4
LOOKUP, REPLAY, TEXTURE = 0x1503195C, 0x1515E544, 0x15094F70
COUNTS = {ENTRY: 3, LOOKUP: 3, vertex.ENTRY: 3, vertex.TRANSFORM: 7, REPLAY: 5, TEXTURE: 9}
OUT, NODE, MODEL, COLORS = 0x90000, 0xA0000, 0xB0000, 0xC0000
VIEW, LIGHTING = 0x800BE9C0, 0x800DCD7C


def compile_owner():
    plan = subprocess.check_output(
        ['make', '--no-print-directory', '-n', '-B', '-o', 'Makefile', 'build/' + OWNER + '.o'],
        cwd=PROJECT, text=True, stderr=subprocess.PIPE)
    cmd, = [shlex.split(line) for line in plan.splitlines() if line.startswith('../ido/')]
    with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as work:
        obj = Path(work).relative_to(PROJECT) / 'triangles.o'
        cmd = cmd[:cmd.index('-o')] + ['-o', str(obj), OWNER]
        assert not any(c.isspace() for arg in cmd for c in arg)
        subprocess.run(cmd, cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


def cases():
    # model, lookup succeeds, slot, matrix present, view, page, actor flags, node bit, lighting
    yield 1, True, 0, True, 0, 1, 0, 0, 0
    yield 2, False, 0, True, 1, 0, 0, 0, 0
    yield 19, True, 1, True, 0, 1, 8, 0, 1
    yield 19, True, 0, False, 1, 0, 12, 0, 0
    yield from itertools.product((2, 19), (True,), (0,), (True,), (0, 2), (1, 3),
                                 (0, 4, 8, 12), (0, 1), (0, 1))


class Triangles(vertex.VertexMachine):
    def __init__(self, code, connected, seed, case):
        model, found, slot, matrices, view, page, flags, bit, lighting = case
        self.found, self.slot = found, slot
        self.actor = vertex.ACTORS + slot * 0x32C
        m = vertex.fixture(seed, (0x3E, 0, slot))
        put(m, self.actor + 0x31C, MODEL)
        put(m, MODEL + 0x75, model, 1)
        put(m, self.actor + 0x1D4, vertex.MATRICES if matrices else 0)
        put(m, self.actor + 0x66, flags | 0xA0, 1)
        put(m, self.actor + 0x301, 0x81, 1)
        put(m, self.actor + 0x302, 0xE2, 1)
        put(m, self.actor + 0x304 + 4 * view, 0x81000000 + view)
        put(m, self.actor + 0x314, 0xD0000)
        put(m, VIEW, page, 1)
        put(m, LIGHTING, lighting)
        put(m, NODE + 4, bit | 0xA0, 1)
        put(m, NODE + 0x28 + 4 * page, COLORS)
        for i, color in enumerate((0x81, 0xE2, 0x73)):
            put(m, COLORS + 0x30C + i, color, 1)
        for i in range(80):
            m[vertex.VERTICES + i] = 0x5A
        for i in range(128):
            m[OUT + i] = 0xAB
        for i in range(16):
            put(m, vertex.ANCHOR + 4 * i, vertex.bits(1.0 if i % 5 == 0 else 0.0))
        super().__init__(code, m, SimpleNamespace(phase=8 * (seed & 1)), entry=ENTRY,
                         arguments=(OUT, slot, view), s={}, connected=connected)

    def record_call(self, target):
        self.calls.append((target, tuple(x & 0xFFFFFFFF for x in self.arguments(COUNTS[target]))))

    def hook(self, target):
        cursor = self.calls[-1][1][0]
        response = {LOOKUP: NODE if self.found else 0, REPLAY: cursor + 16, TEXTURE: cursor + 24}
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xB5000000 + i
        for i in range(4):
            put(self.memory, self.r[29] + i * 4, 0xDEAD0000 + i)
        self.r[2] = response[target]


class VertexTrianglesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.image = (PROJECT / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.retail = struct.unpack_from('>232I', cls.rom, 0x63D74)
        cls.raw = compile_owner()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))
        cls.connected = {}
        for pc, count in ((vertex.ENTRY, 213), (vertex.TRANSFORM, 40)):
            cls.connected.update(zip(range(pc, pc + count * 4, 4), cls.linked(pc, count)))

    @classmethod
    def linked(cls, address, count):
        off = elf_slot_offset(cls.image, address, 4 * count)
        pos = address - 0x15000000 + 0x2D4B0
        assert cls.image[off:off + 4 * count] == cls.rom[pos:pos + 4 * count]
        return struct.unpack_from('>%dI' % count, cls.image, off)

    def test_unguarded_owner(self):
        self.assertEqual(self.words, self.retail)
        self.assertEqual(self.symbols[NAME], ENTRY)
        self.assertEqual(self.linked(ENTRY, 235), self.retail + (0, 0, 0))
        self.assertEqual(len(self.raw[1]), 20)
        self.assertEqual(self.raw, payload(PROJECT / ('build/' + OWNER + '.o'), NAME))
        with (PROJECT / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(row['function'] == NAME for row in csv.DictReader(f)))

    def test_guest_packets(self):
        seen = set()
        for seed, case in enumerate(cases()):
            model, found, slot, matrices, view, page, flags, bit, lighting = case
            m = Triangles(self.words, self.connected, seed, case)
            m.run()
            seen.update(pc for pc in m.visits if ENTRY <= pc < ENTRY + 928)
            tint = model in (2, 19) and found and not slot
            active = tint and matrices
            self.assertEqual(m.r[2], OUT + (104 if active else 0))
            for i in range(5):
                self.assertEqual(read(m.memory, vertex.VERTICES + 16 * i + 12),
                                 0x81E2735A if tint else 0x5A5A5A5A)
            if model not in (2, 19):
                self.assertFalse(m.calls)
            else:
                self.assertEqual(m.calls[0], (LOOKUP, (m.actor, 8, 0)))
            if not active:
                self.assertLessEqual(len(m.calls), 1)
                self.assertEqual(read(m.memory, OUT, 128), int.from_bytes(bytes([0xAB]) * 128, 'big'))
                continue
            self.assertEqual(len(m.calls), 5)
            self.assertEqual(m.calls[1], (vertex.ENTRY, (0, vertex.ANCHOR, vertex.MIDPOINT)))
            self.assertEqual(m.calls[2][0], vertex.TRANSFORM)
            self.assertEqual(read(m.memory, vertex.VERTICES, 6), 0xFFF9FFEFFFF9)
            self.assertEqual(m.calls[3], (REPLAY, (OUT + 8, 0x81000000 + view, 0x81, 0xE2,
                                                   0xD0000 + page * 8)))
            self.assertEqual(m.calls[4], (TEXTURE, (OUT + 32, 0x800903BC, 0, 0, 0, 0, 0, 2, 3)))
            lit = flags != 12 and (flags == 8 or bit) and lighting
            expected = {0: (0xDE000000, 0x80084350),
                        3: (0xD9FFFFFF, 0x20000) if lit else (0xD9FDFFFF, 0),
                        7: (0xDA380003, 0x80089470), 8: (0x01001002, vertex.VERTICES),
                        9: (0xDA380003, vertex.MIDPOINT), 10: (0x0100400A, vertex.VERTICES + 16),
                        11: (0x05000204, 0), 12: (0x05000608, 0)}
            for i in range(16):
                self.assertEqual(tuple(read(m.memory, OUT + 8 * i + j, 4) for j in (0, 4)),
                                 expected.get(i, (0xABABABAB, 0xABABABAB)))
        self.assertEqual(len(seen), 232)

    def test_original_caller(self):
        start, end = 0x1502BC9C, 0x1502BCB8
        window = self.linked(start, 8)
        for seed, case in enumerate(cases()):
            m = Triangles(self.words, self.connected, seed, case)
            m.code.update(zip(range(start, end + 4, 4), window))
            m.code = WindowCode(m.code, m)
            m.code.ends = (end,)
            m.entry = start
            m.r[2], m.r[17], m.r[21] = OUT, case[2], case[4]
            m.r[4:7] = [0xBAD] * 3
            with self.assertRaises(WindowBoundary):
                m.run()
            if case[2]:
                self.assertFalse(m.calls)
                self.assertEqual(m.r[18], OUT)
            else:
                ref = Triangles(self.retail, self.connected, seed, case)
                ref.run()
                self.assertEqual(m.calls, [(ENTRY, (OUT, 0, case[4])), *ref.calls])
                self.assertEqual(m.r[18], ref.r[2])
                # Only the caller's saved s1 and jal return PC differ from a standalone call.
                sp = STACK + ref.case.phase
                put(ref.memory, sp - 128 + 0x30, case[2])
                put(ref.memory, sp - 128 + 0x34, 0x1502BCB4)
                self.assertEqual(m.memory, ref.memory)
                self.assertEqual((m.r[17], m.r[21], m.r[29]), (case[2], case[4], sp))

    def test_negative_controls(self):
        case = list(cases())[4]
        ref = Triangles(self.words, self.connected, 4, case)
        ref.run()
        for i, mask in ((20, 1), (54, 1), (116, 4), (123, 1), (184, 1), (218, 1)):
            changed = list(self.words)
            changed[i] ^= mask
            bad = Triangles(changed, self.connected, 4, case)
            bad.run()
            self.assertNotEqual((ref.calls, ref.memory, ref.r[2]), (bad.calls, bad.memory, bad.r[2]))

    def test_native_32bit_triangles(self):
        rows = ['{' + ','.join(str(int(v)) for v in case) + '}' for case in cases()]
        text = (PROJECT / OWNER).read_text()
        text += '\nstatic const int cases[][9] = {\n' + ',\n'.join(rows) + '\n};\n' + r'''
u8 D_800CC2D0[2 * 0x32C] __attribute__((aligned(4)));
Vtx *D_800C3FC0[2];
s16 D_800C3FC4[2][3];
f32 D_80097D80 = 0.7f;
u8 D_800BE9C0;
s32 D_800DCD7C;
Mtx D_80089470;
Gfx D_80084350[1];
structC1D70Source D_800903BC;
static Vtx vertices[5];
static u8 node[64] __attribute__((aligned(4)));
static u8 colors[0x310], model[0x80], lights[32];
static f32 matrices[10][4][4], state[3];
static Gfx out[16];
static const int *c;
static int calls, error;

s32 func_1503195C(u8 *actor, s32 key, u32 ordinal) {
    if (actor != D_800CC2D0 + c[2] * 0x32C || key != 8 || ordinal != 0 || calls++) error = 1;
    return c[1] ? (s32)node : 0;
}
void func_150A7960(f32 matrix[4][4], f32 x, f32 y, f32 z, f32 *ox, f32 *oy, f32 *oz) {
    if (matrix != matrices[9] || x != -7 || y != -17 || z != -7 || calls++ != 1) error = 2;
    *ox = x;
    *oy = y;
    *oz = z;
}
Gfx *func_1515E544(Gfx *p, s32 address, u8 count, u8 flags, u8 *table) {
    if (p != out + 1 || (u32)address != 0x81000000u + c[4] || count != 0x81 ||
        flags != 0xE2 || table != lights + c[5] * 8 || calls++ != 2) error = 3;
    return p + 2;
}
s32 func_15094F70(s32 p, structC1D70Source *texture, s32 a, u8 *b, s32 d,
                  s32 e, s32 f, s32 g, s32 h) {
    if (p != (s32)(out + 4) || texture != &D_800903BC || a || b || d || e || f ||
        g != 2 || h != 3 || calls++ != 3) error = 4;
    return p + 24;
}

static int run(void) {
    u32 n;
    for (n = 0; n < sizeof(cases) / sizeof(cases[0]); ++n) {
        u8 *actor;
        int i, valid, tint, active, lit;
        Gfx expected[16];
        c = cases[n];
        actor = D_800CC2D0 + c[2] * 0x32C;
        *(u8 **)(actor + 0x31C) = model;
        model[0x75] = c[0];
        *(f32 **)(actor + 0x2D0) = state;
        *(u16 *)(actor + 0x84) = 0x3E;
        *(u8 **)(actor + 0x1D4) = c[3] ? (u8 *)matrices : NULL;
        *(u8 **)(actor + 0x314) = lights;
        ((u32 *)(actor + 0x304))[c[4]] = 0x81000000u + c[4];
        actor[0x301] = 0x81;
        actor[0x302] = 0xE2;
        actor[0x66] = c[6] | 0xA0;
        D_800BE9C0 = c[5];
        D_800DCD7C = c[8];
        D_800C3FC0[c[2]] = vertices;
        node[4] = c[7] | 0xA0;
        ((u8 **)(node + 0x28))[c[5]] = colors;
        colors[0x30C] = 0x81;
        colors[0x30D] = 0xE2;
        colors[0x30E] = 0x73;
        for (i = 0; i < 80; ++i) ((u8 *)vertices)[i] = 0x5A;
        for (i = 0; i < 16; ++i) {
            expected[i].words.w0 = expected[i].words.w1 = 0xABABABAB;
            out[i] = expected[i];
        }
        valid = c[0] == 2 || c[0] == 19;
        tint = valid && c[1] && !c[2];
        active = tint && c[3];
        lit = c[6] != 12 && (c[6] == 8 || c[7]) && c[8];
        calls = error = 0;
        if (func_150368C4(out, c[2], c[4]) != out + (active ? 13 : 0)) return 10;
        if (error) return error;
        if (calls != (active ? 4 : valid)) return 11;
        for (i = 0; i < 5; ++i) {
            u8 *rgb = vertices[i].v.cn;
            if (rgb[0] != (tint ? 0x81 : 0x5A) || rgb[1] != (tint ? 0xE2 : 0x5A) ||
                rgb[2] != (tint ? 0x73 : 0x5A) || rgb[3] != 0x5A) return 12;
        }
        if (active) {
            if (vertices[0].v.ob[0] != -7 || vertices[0].v.ob[1] != -17 ||
                vertices[0].v.ob[2] != -7) return 13;
#define EXPECT(i, a, b) expected[i].words.w0 = (a); expected[i].words.w1 = (u32)(b)
            EXPECT(0, 0xDE000000, D_80084350);
            EXPECT(3, lit ? 0xD9FFFFFF : 0xD9FDFFFF, lit ? 0x20000 : 0);
            EXPECT(7, 0xDA380003, &D_80089470);
            EXPECT(8, 0x01001002, vertices);
            EXPECT(9, 0xDA380003, matrices[4]);
            EXPECT(10, 0x0100400A, vertices + 1);
            EXPECT(11, 0x05000204, 0);
            EXPECT(12, 0x05000608, 0);
#undef EXPECT
        }
        for (i = 0; i < 16; ++i)
            if (out[i].words.w0 != expected[i].words.w0 ||
                out[i].words.w1 != expected[i].words.w1) return 20 + i;
    }
    return 0;
}
''' + START
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'triangles.c'
            source.write_text(text)
            for option in ('-O0', '-O2'):
                exe = source.with_suffix('')
                cmd = native_command(option) + ['-fno-strict-aliasing', str(source), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=PROJECT.parent, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1200])
                subprocess.run([exe], check=True, timeout=20)
