"""Animation vertex history, matrix ABI and signed quantization at 0x15036570."""
import csv
import itertools
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

PROJECT = Path(__file__).resolve().parents[2] / 'conker'
ROM = PROJECT / 'conker.us.bin'
OWNER, NAME = 'src/game/generated_63A20.c', 'func_15036570'
ENTRY, TRANSFORM = 0x15036570, 0x150A7960
ACTORS, TABLE, HISTORY, WEIGHT = 0x800CC2D0, 0x800C3FC0, 0x800C3FC4, 0x80097D80
MATRICES, VERTICES, STATE = 0x30000, 0x60000, 0x70000
ANCHOR, MIDPOINT = MATRICES + 0x240, MATRICES + 0x100


def compile_owner():
    plan = subprocess.check_output(
        ['make', '--no-print-directory', '-n', '-B', '-o', 'Makefile', 'build/' + OWNER + '.o'],
        cwd=PROJECT, text=True, stderr=subprocess.PIPE)
    cmd, = [shlex.split(line) for line in plan.splitlines() if line.startswith('../ido/')]
    with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as work:
        obj = Path(work).relative_to(PROJECT) / 'vertex.o'
        cmd = cmd[:cmd.index('-o')] + ['-o', str(obj), OWNER]
        assert not any(c.isspace() for arg in cmd for c in arg)
        subprocess.run(cmd, cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


def floating(word):
    return struct.unpack('>f', struct.pack('>I', word))[0]


def cases():
    frames = [bits(t) + d for t in (7, 21, 36) for d in (-1, 0, 1)]
    frames.extend([bits(-1), 0, 0x7FC00000])
    return itertools.product((0, 61, 62, 65, 217, 312, 313, 0xFFFF), frames, (0, 1, 3))


def fixture(seed, case):
    animation, frame, slot = case
    m = {STACK + i: (seed * 13 + i * 17) & 255 for i in range(-256, 128)}
    actor = ACTORS + slot * 0x32C
    put(m, actor + 0x84, animation, 2)
    put(m, actor + 0x2D0, STATE)
    put(m, actor + 0x1D4, MATRICES)
    put(m, STATE + 8, frame)
    put(m, WEIGHT, bits(0.7))
    # A single guest address space matters here. History 0 overlaps pointer 1.
    put(m, TABLE + slot * 4, VERTICES)
    for i in range(3):
        put(m, HISTORY + slot * 6 + i * 2, seed * 2019 - 137 * i, 2)
    for i in range(32):
        put(m, VERTICES + 2 * i, seed * 1151 - 1377 * i, 2)
    for base in (ANCHOR, MIDPOINT):
        for i in range(16):
            v = (((seed + 13 * i) % 25) - 12) / 16 if i < 12 else (-123.5 if base == ANCHOR else 903.25)
            put(m, base + i * 4, bits(v))
    return m


class VertexMachine(FactoryOracle):
    def record_call(self, target):
        if target == ENTRY:
            self.incoming = tuple(self.arguments(3))
        elif target == TRANSFORM:
            self.calls.append(tuple(self.arguments(7)))
        else:
            raise AssertionError(hex(target))

    def hook(self, target):
        raise AssertionError(hex(target))

    def execute(self, word):
        # Ordered comparisons are false for the NaN fixture.
        if word >> 21 == 0x230 and word & 63 in (60, 62):
            a = floating(self.f[word >> 11 & 31])
            b = floating(self.f[word >> 16 & 31])
            self.condition = a < b if word & 63 == 60 else a <= b
        else:
            super().execute(word)


class AnimationVertexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.retail = struct.unpack_from('>213I', cls.rom, 0x63A20)
        cls.image = (PROJECT / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.raw = compile_owner()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))
        off = elf_slot_offset(cls.image, TRANSFORM, 160)
        cls.provider = dict(zip(range(TRANSFORM, TRANSFORM + 160, 4),
                                struct.unpack_from('>40I', cls.image, off)))

    def test_linked_slot_and_register_cycle(self):
        padded = payload(PROJECT / ('build/' + OWNER + '.o'), NAME)
        self.assertEqual(self.raw[1], padded[1])
        self.assertEqual(len(padded[1]), 12)
        self.assertEqual(tuple(bound_blob(*padded, self.symbols)), self.retail)
        self.assertEqual(len(self.words), len(self.retail))
        expected = list(self.words)
        slots = []
        for define, sub, add, old, new in ((152, 157, 160, 2, 12), (155, 167, 170, 12, 14),
                                           (158, 176, 179, 14, 2)):
            for i, shift in ((define, 6), (sub, 16), (add, 11)):
                self.assertEqual(expected[i] >> shift & 31, old)
                expected[i] ^= (new ^ old) << shift
                slots.append(i)
        self.assertEqual(tuple(expected), self.retail)
        with (PROJECT / 'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.DictReader(f) if r['function'] == NAME]
        self.assertEqual([int(r['offset'], 16) for r in rows], sorted(i * 4 for i in slots))
        for symbol, address in ((NAME, ENTRY), ('func_150A7960', TRANSFORM), ('D_800C3FC4', HISTORY),
                                ('D_800C3FC0', TABLE), ('D_800CC2D0', ACTORS), ('D_80097D80', WEIGHT)):
            self.assertEqual(self.symbols[symbol], address)
        for address, size in ((ENTRY, 852), (TRANSFORM, 160)):
            pos = address - 0x15000000 + 0x2D4B0
            off = elf_slot_offset(self.image, address, size)
            self.assertEqual(self.image[off:off + size], self.rom[pos:pos + size])
        self.assertEqual(struct.unpack_from('>I', self.image, elf_slot_offset(self.image, WEIGHT, 4))[0],
                         bits(0.7))

    def machine(self, words, seed, case):
        return VertexMachine(words, fixture(seed, case), SimpleNamespace(phase=8 * (seed & 1)),
                             entry=ENTRY, arguments=(case[2], ANCHOR, MIDPOINT),
                             s={}, connected=self.provider)

    def test_guest_history_and_transform(self):
        coverage = set()
        for seed, case in enumerate(cases()):
            ref = self.machine(self.retail, seed, case)
            raw = self.machine(self.words, seed, case)
            ref.run()
            raw.run()
            self.assertEqual(raw.memory, ref.memory)
            self.assertEqual(raw.trace, ref.trace)
            self.assertEqual(raw.calls, ref.calls)
            self.assertEqual(raw.r[29], STACK + raw.case.phase)
            self.assertEqual(len(raw.calls), 1)
            anim, frame, slot = case
            anchor = (anim in (62, 65) or (anim == 312 and floating(frame) >= 36)
                      or (anim in (61, 217) and floating(frame) > 21))
            self.assertEqual(raw.calls[0][0], ANCHOR if anchor else MIDPOINT)
            self.assertEqual(raw.calls[0][4:], tuple(STACK + raw.case.phase - (4 if anchor else 16)
                                                   - i * 4 for i in range(3)))
            for i in (0, 2, 4):
                self.assertEqual(read(raw.memory, HISTORY + slot * 6 + i, 2),
                                 read(raw.memory, VERTICES + i, 2))
            coverage.update(raw.visits)
        self.assertEqual(len(coverage), 213 + 40)

    def test_original_caller_window(self):
        # The caller is being recovered separately. Take its matrix check and JAL from ROM.
        start, after, null = 0x15036A80, 0x15036AA4, 0x15036C50
        window = struct.unpack_from('>9I', self.rom, 0x63F30)
        for seed, case in enumerate(cases()):
            if case[2] != 0:
                continue
            ref = self.machine(self.retail, seed, case)
            ref.run()
            for base in (0, MATRICES):
                m = self.machine(self.words, seed, case)
                put(m.memory, ACTORS + 0x1D4, base)
                m.entry = start
                m.code.update(zip(range(start, after, 4), window))
                for pc in (after, null):
                    m.code[pc] = struct.unpack_from('>I', self.rom, pc - 0x15000000 + 0x2D4B0)[0]
                m.code = WindowCode(m.code, m)
                m.code.ends = (after, null)
                m.r[4:7] = [0, 0xBAD, 0xBAD]
                m.r[8], m.r[16], m.r[17] = TABLE, ACTORS, 0x123456
                with self.assertRaises(WindowBoundary):
                    m.run()
                if base:
                    self.assertEqual(m.incoming, (0, ANCHOR, MIDPOINT))
                    self.assertEqual(m.calls, ref.calls)
                    for p, v in ref.memory.items():
                        if not STACK - 256 <= p < STACK + 128:
                            self.assertEqual(m.memory[p], v)
                    self.assertEqual(read(m.memory, STACK + m.case.phase + 0x38), MIDPOINT)
                    self.assertEqual(read(m.memory, STACK + m.case.phase + 0x3C), TABLE)
                else:
                    self.assertFalse(m.calls)
                    self.assertEqual(m.r[2], 0x123456)

    def test_negative_controls(self):
        for i, mask in ((31, 0x10), (41, 8), (64, 14 << 11), (86, 0x20), (157, 2 << 16), (209, 2)):
            for seed, case in enumerate(cases()):
                changed = list(self.words)
                changed[i] ^= mask
                ref = self.machine(self.retail, seed, case)
                bad = self.machine(changed, seed, case)
                ref.run()
                bad.run()
                if (ref.calls != bad.calls or any(bad.memory.get(k) != v for k, v in ref.memory.items()
                                                 if not STACK - 256 <= k < STACK + 128)):
                    break
            else:
                self.fail('Ineffective mutation at word %d' % i)

    def test_native_32bit_history(self):
        rows = []
        for seed, case in enumerate(cases()):
            m = self.machine(self.retail, seed, case)
            m.run()
            result = [read(m.memory, VERTICES + i, 2) for i in (0, 2, 4)]
            args = m.calls[0]
            values = [seed, *case, *result, int(args[0] == ANCHOR), *args[1:4]]
            rows.append('{' + ','.join('0x%Xu' % v for v in values) + '}')
        source = (PROJECT / OWNER).read_text()
        source = source[:source.index('\n}', source.index('void ' + NAME + '(')) + 2]
        text = source + '\nstatic const u32 cases[][11] = {\n' + ',\n'.join(rows) + '\n};\n' + r'''
/* Individual native calls use separate fixtures. Guest tests cover the overlapping labels. */
u8 D_800CC2D0[4 * 0x32C] __attribute__((aligned(4)));
Vtx *D_800C3FC0[4];
s16 D_800C3FC4[4][3];
f32 D_80097D80 = 0.7f;
static Vtx v[4];
static f32 a[4][4], b[4][4], state[3];
static u32 calls, args[4];
typedef union { u32 word; f32 number; } Bits;

void func_150A7960(f32 mat[4][4], f32 x, f32 y, f32 z, f32 *ox, f32 *oy, f32 *oz) {
    f32 out[3];
    int i;
    calls++;
    args[0] = mat == a ? 1 : mat == b ? 0 : 2;
    args[1] = ((Bits){ .number = x }).word;
    args[2] = ((Bits){ .number = y }).word;
    args[3] = ((Bits){ .number = z }).word;
    for (i = 0; i < 3; ++i)
        out[i] = (mat[0][i] * x + mat[1][i] * y) + (mat[2][i] * z + mat[3][i]);
    *ox = out[0];
    *oy = out[1];
    *oz = out[2];
}

static int run(void) {
    u32 n;
    for (n = 0; n < sizeof(cases) / sizeof(cases[0]); ++n) {
        const u32 *r = cases[n];
        int i, seed = r[0], slot = r[3];
        u8 *actor = D_800CC2D0 + 0x32C * slot;
        *(u16 *)(actor + 0x84) = r[1];
        *(f32 **)(actor + 0x2D0) = state;
        state[2] = ((Bits){ .word = r[2] }).number;
        D_800C3FC0[slot] = v;
        for (i = 0; i < 3; ++i)
            D_800C3FC4[slot][i] = seed * 2019 - 137 * i;
        for (i = 0; i < 32; ++i)
            ((u16 *)v)[i] = seed * 1151 - i * 1377;
        for (i = 0; i < 16; ++i) {
            f32 t = ((seed + 13 * i) % 25 - 12) / 16.0f;
            a[i / 4][i % 4] = i < 12 ? t : -123.5f;
            b[i / 4][i % 4] = i < 12 ? t : 903.25f;
        }
        calls = 0;
        func_15036570(slot, a, b);
        if (calls != 1) return 1;
        for (i = 0; i < 4; ++i)
            if (args[i] != r[7 + i]) return 2;
        for (i = 0; i < 3; ++i)
            if ((u16)v[0].v.ob[i] != r[4 + i] || (u16)D_800C3FC4[slot][i] != r[4 + i]) return 3;
        for (i = 3; i < 32; ++i)
            if (((u16 *)v)[i] != (u16)(seed * 1151 - i * 1377)) return 4;
    }
    return 0;
}
''' + START
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / 'vertex.c'
            path.write_text(text)
            for option in ('-O0', '-O2'):
                exe = path.with_suffix('')
                cmd = native_command(option) + ['-fno-strict-aliasing', str(path), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=PROJECT.parent, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1200])
                subprocess.run([exe], check=True, timeout=20)
