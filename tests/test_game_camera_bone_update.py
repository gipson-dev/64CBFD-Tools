"""Camera-relative bone orientation, signed zero and live scale loads at 0x15036310."""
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
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

PROJECT = Path(__file__).resolve().parents[2] / 'conker'
ROM = PROJECT / 'conker.us.bin'
OWNER, NAME = 'src/game/generated_637C0.c', 'func_15036310'
ENTRY = 0x15036310
PARENT, HELPER = 0x150345E4, 0x150440A0
ROOT, CAMERA_PTR = 0x800CC2D0, 0x800DBFF0
CAMERA, MATRIX = 0x80000, 0x50000


def compile_owner():
    plan = subprocess.check_output(
        ['make', '--no-print-directory', '-n', '-B', '-o', 'Makefile', 'build/' + OWNER + '.o'],
        cwd=PROJECT, text=True, stderr=subprocess.PIPE)
    cmd, = [shlex.split(line) for line in plan.splitlines() if line.startswith('../ido/')]
    with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as work:
        obj = Path(work).relative_to(PROJECT) / 'bone.o'
        cmd = cmd[:cmd.index('-o')] + ['-o', str(obj), OWNER]
        assert not any(c.isspace() for arg in cmd for c in arg)
        subprocess.run(cmd, cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


def direct_cases():
    # Keep both signs of zero. Folding products by zero changes helper arguments.
    axes = (-1.0, -0.0, 0.0, 1.0)
    for x, y, z, rotate, phase in itertools.product(axes, axes, axes, (0, 1), (0, 8)):
        yield (0, 0, rotate, 1., 1., True, phase, (x, y, z))
    for slot, bone, rotate, h, v, valid, phase in itertools.product(
            (0, 25), (4, 9), (0, -1), (1., -0., -1.25), (1., .5, -1.), (False, True), (0, 8)):
        yield (slot, bone, rotate, h, v, valid, phase, (-1., 1.25, -0.))


def initial(i, bone):
    return (i - 81) * .25 if bone else 0.


class BoneMachine(FactoryOracle):
    """Run the target or enter through the original caller with a controlled matrix writer."""

    def __init__(self, body, case, parent=None, gate=0):
        slot, bone, rotate, h, v, valid, phase, camera = case
        self.live = h, v
        self.bone_calls = []
        self.actor = actor = ROOT + 0x32C * slot
        m = {STACK + i: (i * 17 + 0xA5) & 255 for i in range(-0x600, 0x180)}
        m.update({actor + i: 0 for i in range(0x32C)})
        put(m, actor + 4, 4, 1)
        put(m, actor + 0x1D4, MATRIX if valid else 0)
        put(m, actor + 0x14C, bits(7.))
        put(m, actor + 0x150, bits(9.))
        put(m, 0x800BE616, gate, 1)
        put(m, CAMERA_PTR, CAMERA if valid else 0)
        for i, val in enumerate(camera):
            put(m, CAMERA + 0x2F8 + i * 4, bits(val))
        for i in range(160):
            put(m, MATRIX + 4 * i, bits(initial(i, bone)))
        super().__init__(parent or body, m, SimpleNamespace(phase=phase),
                         entry=PARENT if parent else ENTRY, s={},
                         arguments=(slot,) if parent else (0, slot, bone, rotate),
                         connected=dict(zip(range(ENTRY, ENTRY + 596, 4), body)) if parent else {})

    def execute(self, w):
        # neg.s toggles the sign bit even for zero.
        if w >> 26 == 17 and (w >> 21 & 31) == 16 and w & 63 == 7:
            self.f[w >> 6 & 31] = self.f[w >> 11 & 31] ^ 0x80000000
            return
        return super().execute(w)

    def record_call(self, target):
        if target == ENTRY:
            self.bone_calls.append(tuple(self.arguments(4)))
            return
        assert target == HELPER
        args = tuple(x & 0xFFFFFFFF for x in self.arguments(10))
        self.calls.append((target, args))
        self.events.append(('CALL', target, args))

    def hook(self, target):
        assert target == HELPER
        for i, value in enumerate(self.live):
            put(self.memory, self.actor + 0x14C + 4 * i, bits(value))
        for i in range(16):
            put(self.memory, self.r[4] + 4 * i, bits((i - 6) * .5))
        for i in range(4):
            self.put(self.r[29] + i * 4, 0xB5000000 + i, 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xA5000000 + i
        self.f[:20] = [0xA5000000 + i for i in range(20)]
        self.hi, self.lo = 0xA5000010, 0xA5000011


def cross(a, b):
    return tuple(a[i] * b[j] - a[j] * b[i] for i, j in ((1, 2), (2, 0), (0, 1)))


def helper_args(case, bone):
    # All finite dyadic fixture values stay exact in single precision.
    eye = tuple(initial(bone * 16 + i, case[1]) for i in range(12, 15))
    x, y, z = (c - e for c, e in zip(case[-1], eye))
    direction = (z, y, -x) if case[2] else (x, y, z)
    at = tuple(e - d for e, d in zip(eye, direction))
    up = cross(direction, cross(direction, (0., 1., 0.)))
    return (MATRIX + 64 * bone, *map(bits, eye + at + up))


class CameraBoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.image = (PROJECT / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.retail = struct.unpack_from('>149I', cls.rom, 0x637C0)
        cls.raw = compile_owner()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))
        cls.parent = cls.linked(PARENT, 81)

    @classmethod
    def linked(cls, address, count):
        off = elf_slot_offset(cls.image, address, 4 * count)
        pos = address - 0x15000000 + 0x2D4B0
        assert cls.image[off:off + 4 * count] == cls.rom[pos:pos + 4 * count]
        return struct.unpack_from('>%dI' % count, cls.image, off)

    def test_unguarded_owner(self):
        self.assertEqual(self.words, self.retail)
        self.assertEqual(self.symbols[NAME], ENTRY)
        self.assertEqual(self.linked(ENTRY, 152), self.retail + (0, 0, 0))
        self.assertEqual(len(self.raw[1]), 5)
        self.assertEqual(self.raw, payload(PROJECT / ('build/' + OWNER + '.o'), NAME))
        with (PROJECT / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(row['function'] == NAME for row in csv.DictReader(f)))

    def check_run(self, case, parent=None, gate=0, words=None):
        slot, bone, rotate, h, v, valid, phase, camera = case
        m = BoneMachine(words or self.words, case, parent, gate)
        m.run()
        wanted = [] if not valid or gate else [9, 4] if parent else [bone]
        if parent:
            self.assertEqual(m.bone_calls, [(0, slot, b, 0) for b in wanted])
        self.assertEqual(m.calls, [(HELPER, helper_args(case, b)) for b in wanted])
        for i in range(160):
            value = initial(i, bone)
            if i // 16 in wanted:
                k = i % 16
                value = (k - 6) * .5
                if k < 12 and k % 4 != 3:
                    value *= v if k % 4 == 1 else h
            self.assertEqual(read(m.memory, MATRIX + 4 * i), bits(value), (case, i))
        return m

    def test_guest_scales_and_zero_signs(self):
        seen = set()
        for case in direct_cases():
            seen.update(self.check_run(case).visits)
        self.assertEqual(seen, set(range(ENTRY, ENTRY + 596, 4)))

    def test_original_caller(self):
        for slot, h, v, valid, gate in itertools.product(
                (0, 25), (1., -0., -1.25), (1., .5, -1.), (False, True), (0, 1)):
            case = (slot, 9, 0, h, v, valid, 8 if slot else 0, (-1., 1.25, -0.))
            self.check_run(case, self.parent, gate)

    def test_negative_controls(self):
        case = (25, 9, 1, -1.25, .5, True, 0, (-1., 1.25, -0.))
        self.check_run(case)
        # Drop the rotation, an up-vector argument, and the last XZ and Y writes.
        for address, op in ((0x150363C0, 0x46000487), (0x15036434, 0xE7A2001C),
                            (0x15036510, 0xE4860028), (0x15036550, 0xE4860024)):
            words = list(self.words)
            index = (address - ENTRY) // 4
            self.assertEqual(words[index], op)
            words[index] = 0
            with self.assertRaises(self.failureException):
                self.check_run(case, words=words)

    def test_native_32(self):
        rows = []
        for case in direct_cases():
            slot, bone, rotate, h, v, valid, phase, camera = case
            row = (slot, bone, rotate & 0xFFFFFFFF, bits(h), bits(v), int(valid),
                   *map(bits, camera), *helper_args(case, bone)[1:])
            rows.append('{' + ', '.join(hex(i) for i in row) + '}')
        # Linux enters _start without a call frame. Realign before GCC's SSE spills.
        text = (PROJECT / OWNER).read_text() + '\nstatic const u32 cases[][18] = {\n'
        text += ',\n'.join(rows) + '\n};\n' + r'''
struct127 D_800CC2D0[26];
static struct108 camera;
struct108 *D_800DBFF0;
static BoneMatrix15036310 matrices[10];
static const u32 *c;
static int calls, error;

static f32 as_float(u32 word) {
    union {u32 u; f32 f;} t = {.u = word};
    return t.f;
}
static u32 as_word(f32 value) {
    union {u32 u; f32 f;} t = {.f = value};
    return t.u;
}

void func_150440A0(f32 m[4][4], f32 x, f32 y, f32 z, f32 a, f32 b, f32 d,
                  f32 u, f32 v, f32 w) {
    f32 args[] = {x, y, z, a, b, d, u, v, w};
    int i;
    if (m != matrices[c[1]] || calls++) error = 1;
    for (i = 0; i < 9; ++i)
        if (as_word(args[i]) != c[9+i]) error = 2 + i;
    D_800CC2D0[c[0]].xz_scale = as_float(c[3]);
    D_800CC2D0[c[0]].y_scale = as_float(c[4]);
    for (i = 0; i < 16; ++i) m[i/4][i%4] = (i - 6) * .5f;
}

static int run(void) {
    u32 n;
    for (n = 0; n < sizeof(cases) / sizeof(cases[0]); ++n) {
        int i;
        struct127 *owner;
        c = cases[n];
        owner = &D_800CC2D0[c[0]];
        owner->unk1D4 = c[5] ? (struct255 *)matrices : NULL;
        owner->xz_scale = 7.f;
        owner->y_scale = 9.f;
        D_800DBFF0 = c[5] ? &camera : NULL;
        camera.unk2F8 = as_float(c[6]);
        camera.unk2FC = as_float(c[7]);
        camera.unk300 = as_float(c[8]);
        for (i = 0; i < 160; ++i)
            matrices[i/16][i/4%4][i%4] = c[1] ? (i - 81) * .25f : 0.f;
        calls = error = 0;
        func_15036310(0, c[0], c[1], (s32)c[2]);
        if (error) return error;
        if ((u32)calls != c[5]) return 11;
        for (i = 0; i < 160; ++i) {
            int k = i % 16;
            f32 expected = c[1] ? (i - 81) * .25f : 0.f;
            if (c[5] && (u32)i/16 == c[1]) {
                expected = (k - 6) * .5f;
                if (k < 12 && k%4 != 3) expected *= as_float(c[k%4 == 1 ? 4 : 3]);
            }
            if (as_word(matrices[i/16][i/4%4][i%4]) != as_word(expected)) return 12;
        }
    }
    return 0;
}
''' + START.replace('void _start', '__attribute__((force_align_arg_pointer)) void _start')
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'bone.c'
            source.write_text(text)
            for option in ('-O0', '-O2'):
                exe = source.with_suffix('')
                cmd = native_command(option) + ['-fno-strict-aliasing', str(source), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=PROJECT.parent, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1200])
                subprocess.run([exe], check=True, timeout=20)
