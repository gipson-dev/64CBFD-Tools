"""Fallback actor query at 0x150380C0, including its sentinel wrapper and spill slots."""
import csv
import random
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
OWNER, NAME = 'src/game/generated_64120.c', 'func_150380C0'
ENTRY = 0x150380C0
PARENT, PRIMARY, HELPER = 0x1503B708, 0x15037880, 0x15037698
ROOT, FLAGS = 0x800CC2D0, 0x800C35EA
OUT, DIST = 0x50000, 0x50100
STRIDE = 0x32C
SENTINEL = bits(-99999.)
SPILLS = {178: 0xAFA90048, 189: 0x8FA90048}


def compile_owner():
    plan = subprocess.check_output(
        ['make', '--no-print-directory', '-n', '-B', '-o', 'Makefile', 'build/' + OWNER + '.o'],
        cwd=PROJECT, text=True, stderr=subprocess.PIPE)
    cmd, = [shlex.split(line) for line in plan.splitlines() if ' -o build/' + OWNER + '.o.compact ' in line]
    with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as work:
        obj = Path(work).relative_to(PROJECT) / 'query.o'
        cmd = cmd[:cmd.index('-o')] + ['-o', str(obj), OWNER]
        assert not any(c.isspace() for arg in cmd for c in arg)
        subprocess.run(cmd, cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


def fixture(seed):
    rng = random.Random(211 + seed)
    slot = (0, 10, 24, 25)[seed % 4]
    actors = []
    for i in range(26):
        actors.append(SimpleNamespace(
            active=rng.randrange(4), kind=rng.choice((1, 4, 5, 44, 45, 173, 174, 175, 255)),
            owner=rng.choice((0, slot + 1, 2, 7)), flag=rng.choice((1, 255)), number=i + 32,
            position=tuple(rng.randrange(-25, 26) for _ in range(3)),
            point=tuple(rng.randrange(-32768, 32768) for _ in range(3))))
    return SimpleNamespace(
        seed=seed, slot=slot, phase=8 if seed & 4 else 0, actors=actors,
        disabled=(int(seed == 0), int(seed == 1)), radius=seed % 8,
        category=rng.choice((0, 4, 5)), focus=rng.randrange(25), state=rng.choice((1, 12, 3)),
        distance=(0., 100., 500., 10000.)[seed % 4], preferred=rng.choice((4, 5, 173, 174, 255)),
        filter=seed % 2, wide=seed % 3)


def args(c):
    return (OUT, 4, 9, c.slot, bits(90.), c.preferred, DIST, 2, c.filter, c.wide, 3)


def reference(c, accept_all=False):
    # Integer positions keep each squared distance exactly representable in float32.
    origin = c.actors[c.slot]
    radius_squared = 1600000000 if c.wide else (8 * c.radius) ** 2
    distance = c.distance
    calls = []
    result = 0
    output = (SENTINEL,) * 3
    for i, a in enumerate(c.actors[:25]):
        if 1 in c.disabled:
            break
        if not a.active or a.kind == 255 or i == c.slot:
            continue
        if a.owner == c.slot + 1 or origin.owner == i + 1:
            continue
        if a.kind == origin.kind and origin.kind in (5, 173, 174, 175):
            continue
        if origin.kind == 45 and a.kind == 44:
            continue
        if a.flag == 255 and (c.filter or c.category == 4):
            continue
        if a.flag != 255 and c.category == 5:
            continue
        delta = sum((x - y)**2 for x, y in zip(a.position, origin.position))
        if i == c.focus and c.state in (1, 12):
            delta = 0
        if a.kind != c.preferred and delta >= min(distance, radius_squared):
            continue
        x, z, y = a.point
        point = tuple(map(bits, (x, y, z)))
        calls.append((c.slot, 4, 9, *point, OUT, bits(90.), 2, 3))
        if accept_all or (len(calls) + c.seed) % 3:
            result, output, distance = a.number + 1, point, delta
            if a.kind == c.preferred:
                break
    return result, output, bits(distance), calls


def memory(c):
    m = {STACK + i: i & 255 for i in range(-512, 384)}
    m.update(dict.fromkeys(range(ROOT, ROOT + STRIDE * 26), 0))
    for i, a in enumerate(c.actors):
        p = ROOT + i * STRIDE
        put(m, p, a.active)
        for offset, value in ((4, a.kind), (0x65, a.owner), (0x127, a.flag), (0x13B, a.number)):
            put(m, p + offset, value, 1)
        for j in range(3):
            put(m, p + 20 + j * 4, bits(a.position[j]))
            put(m, p + 0x1A4 + 2 * (j + int(j > 0)), a.point[j] & 65535, 2)
    p = ROOT + c.slot * STRIDE
    put(m, p + 0x23D, c.radius, 1)
    put(m, p + 0x2F8, c.category, 2)
    put(m, p + 0x222, c.focus, 1)
    put(m, p + 0x223, c.state, 1)
    for j in range(2):
        put(m, FLAGS + j, c.disabled[j], 1)
    for j, v in enumerate((SENTINEL, bits(1600000000.), SENTINEL)):
        put(m, 0x8009863C + j * 4, v)
        put(m, OUT + 4 * j, 0xDEADBEEF)
        put(m, 0x800C3FD0 + 4 * j, 0xDEADBEEF)
    put(m, 0x800986EC, SENTINEL)
    put(m, DIST, bits(c.distance))
    for j, v in enumerate(args(c)[4:]):
        put(m, STACK + c.phase + 16 + 4 * j, v)
    return m


class QueryMachine(FactoryOracle):
    def __init__(self, body, c, parent=None, override=False):
        self.forwarded = []
        self.override = override
        super().__init__(parent or body, memory(c), c, entry=PARENT if parent else ENTRY,
                         s={}, arguments=args(c),
                         connected=dict(zip(range(ENTRY, ENTRY + 936, 4), body)) if parent else {})

    def record_call(self, target):
        if target == ENTRY:
            self.forwarded.append(tuple(self.arguments(11)))
        elif target == PRIMARY:
            assert tuple(self.arguments(2)) == (self.case.slot, OUT)
        else:
            assert target == HELPER
            self.calls.append(tuple(x & 0xFFFFFFFF for x in self.arguments(10)))

    def hook(self, target):
        if target == PRIMARY:
            success = self.override
        else:
            assert target == HELPER
            success = (len(self.calls) + self.case.seed) % 3 != 0
            if success:
                for j, word in enumerate(self.calls[-1][3:6]):
                    put(self.memory, OUT + j * 4, word)
        # Force both spilled registers and the live distance to be restored.
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xA5000000 + i
        self.f[:20] = [0xA5000000 + i for i in range(20)]
        self.r[2] = int(success)

    def output(self):
        return tuple(read(self.memory, OUT + i * 4) for i in range(3))


class ActorSelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.image = (PROJECT / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.retail = struct.unpack_from('>234I', cls.rom, 0x65570)
        cls.raw = compile_owner()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))
        cls.parent = cls.linked(PARENT, 45)

    @classmethod
    def linked(cls, address, count):
        off = elf_slot_offset(cls.image, address, 4 * count)
        pos = address - 0x15000000 + 0x2D4B0
        assert cls.image[off:off + 4 * count] == cls.rom[pos:pos + 4 * count]
        return struct.unpack_from('>%dI' % count, cls.image, off)

    def test_guarded_owner(self):
        self.assertEqual(self.linked(ENTRY, 234), self.retail)
        self.assertEqual(len(self.raw[1]), 15)
        padded = payload(PROJECT / ('build/' + OWNER + '.o'), NAME)
        self.assertEqual(self.raw[1], padded[1])
        self.assertEqual(tuple(bound_blob(*padded, self.symbols)), self.retail)
        with (PROJECT / 'retail_word_patches.us.csv').open(newline='') as f:
            guards = [row for row in csv.DictReader(f) if row['function'] == NAME]
        self.assertEqual([(int(r['offset'], 16), int(r['expected'], 16), int(r['replacement'], 16))
                          for r in guards], [(4 * i, w, w + 8) for i, w in SPILLS.items()])
        self.assertEqual(len(self.words), 234)
        self.assertEqual([i for i, word in enumerate(self.words) if word != self.retail[i]], list(SPILLS))
        for i, value in SPILLS.items():
            self.assertEqual((self.words[i], self.retail[i]), (value, value + 8))
            self.assertNotIn(i * 4, self.raw[1])
        for words in (self.words, self.retail):
            accesses = [i for i, op in enumerate(words) if op >> 26 >= 32 and
                        op >> 21 & 31 == 29 and op & 65535 in (64, 68, 72, 76, 80)]
            self.assertEqual(accesses, [177, 178, 188, 189])
            self.assertEqual((words[177], words[188]), (0xAFA80044, 0x8FA80044))

    def test_guest_selection(self):
        seen = set()
        for seed in range(256):
            c = fixture(seed)
            expected = reference(c)
            for body in (self.words, self.retail):
                m = QueryMachine(body, c)
                m.run()
                self.assertEqual((m.r[2], m.output(), read(m.memory, DIST), m.calls), expected, seed)
                seen.update(m.visits)
        # Both paths around each branch-likely pair skip a duplicate byte load.
        self.assertEqual([i for i in range(234) if ENTRY + 4 * i not in seen], [79, 93])

    def test_original_caller(self):
        for seed in range(64):
            c = fixture(seed)
            override = seed % 4 == 0
            m = QueryMachine(self.retail, c, self.parent, override)
            m.run()
            self.assertEqual(m.forwarded, [] if override else [args(c)])
            expected = ((SENTINEL,) * 3, bits(c.distance), []) if override else reference(c)[1:]
            self.assertEqual((m.output(), read(m.memory, DIST), m.calls), expected)
            self.assertEqual([read(m.memory, 0x800C3FD0 + i * 4) for i in range(3)], [SENTINEL] * 3)

    def test_negative_controls(self):
        # Delete each observable publication or the returned one-based increment.
        for address in (0x150383D8, 0x15038434, 0x15038444, 0x15038448):
            words = list(self.retail)
            words[(address - ENTRY) // 4] = 0
            for seed in range(32):
                c = fixture(seed)
                m = QueryMachine(words, c)
                m.run()
                if (m.r[2], m.output(), read(m.memory, DIST), m.calls) != reference(c):
                    break
            else:
                self.fail(hex(address))

    def test_native_32(self):
        source = (PROJECT / OWNER).read_text()
        query = source[source.index('#define QUERY_ACTOR'):source.index('#undef QUERY_ACTOR')]
        text = '#include <ultra64.h>\n' + NATIVE + query
        rows = []
        for seed in range(256):
            c = fixture(seed)
            result, output, distance, calls = reference(c)
            values = [c.slot, *c.disabled, c.radius, c.category, c.focus, c.state, bits(c.distance),
                      c.preferred, c.filter, c.wide, result, *output, distance, len(calls)]
            for a in c.actors:
                values.extend([a.active, a.kind, a.owner, a.flag, a.number, *a.position, *a.point])
            for call in calls:
                values.extend(call[3:6])
            rows.append('{' + ','.join(str(i) for i in values) + '}')
        text += '\nstatic const u32 cases[][388] = {\n' + ',\n'.join(rows) + '\n};\n'
        text += RUN + START.replace('void _start', '__attribute__((force_align_arg_pointer)) void _start')
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'selection.c'
            source.write_text(text)
            for option in ('-O0', '-O2', '-O3'):
                exe = source.with_suffix('')
                cmd = native_command(option) + ['-fno-strict-aliasing', str(source), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=PROJECT.parent, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1200])
                subprocess.run([exe], check=True, timeout=20)



NATIVE = r'''
u8 D_800CC2D0[26 * 0x32C] __attribute__((aligned(4)));
u8 D_800CC40B[26 * 0x32C], D_800C35EA[2];
f32 D_8009863C = -99999.f, D_80098640 = 1600000000.f, D_80098644 = -99999.f;
static f32 out[3];
static const u32 *c;
static int seed, error, calls;
static u32 word(f32 f) { union {f32 f; u32 u;} v = {.f = f}; return v.u; }
s32 func_15037698(s32 slot, s32 source, s32 basis, f32 x, f32 y, f32 z,
                  f32 *output, f32 limit, s32 bypass, s32 mode) {
    const u32 *expected = c + 303 + calls * 3;
    if ((u32)slot != c[0] || source != 4 || basis != 9 || output != out ||
        limit != 90.f || bypass != 2 || mode != 3 || (u32)calls >= c[16] ||
        word(x) != expected[0] || word(y) != expected[1] || word(z) != expected[2]) error = 1;
    if ((++calls + seed) % 3 == 0) return 0;
    output[0] = x;
    output[1] = y;
    output[2] = z;
    return 1;
}
'''

RUN = r'''
static int run(void) {
    for (seed = 0; seed < 256; ++seed) {
        int i, j;
        u8 *origin;
        union {u32 u; f32 f;} distance;
        c = cases[seed];
        D_800C35EA[0] = c[1];
        D_800C35EA[1] = c[2];
        for (i = 0; i < 26; ++i) {
            const u32 *a = c + 17 + 11*i;
            u8 *p = D_800CC2D0 + 0x32C*i;
            *(s32 *)p = a[0];
            p[4] = a[1];
            p[0x65] = a[2];
            p[0x127] = a[3];
            D_800CC40B[0x32C*i] = p[0x13B] = a[4];
            for (j = 0; j < 3; ++j) *(f32 *)(p + 20 + 4*j) = (s32)a[5+j];
            *(s16 *)(p + 0x1A4) = a[8];
            *(s16 *)(p + 0x1A8) = a[9];
            *(s16 *)(p + 0x1AA) = a[10];
        }
        origin = D_800CC2D0 + 0x32C*c[0];
        origin[0x23D] = c[3];
        *(u16 *)(origin + 0x2F8) = c[4];
        origin[0x222] = c[5];
        origin[0x223] = c[6];
        distance.u = c[7];
        calls = error = 0;
        out[0] = out[1] = out[2] = 7.f;
        if ((u32)func_150380C0(out, 4, 9, c[0], 90.f, c[8], &distance.f, 2, c[9], c[10], 3)
            != c[11]) return 2;
        if (error || (u32)calls != c[16] || distance.u != c[15]) return 3;
        for (i = 0; i < 3; ++i) if (word(out[i]) != c[12+i]) return 4;
    }
    return 0;
}
'''
