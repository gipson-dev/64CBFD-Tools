"""Scene node command stream, helper ABI and light-buffer spill regression tests."""
import csv
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START


PROJECT = Path(__file__).resolve().parents[2] / 'conker'
ROM = PROJECT / 'conker.us.bin'
OWNER = 'src/game/generated_5D2C0.c'
NAME = 'func_150311C4'
ENTRY = 0x150311C4
OUT, NODE, LISTS, SETTINGS = 0x50020, 0x30000, 0x44000, 0x60000
ACTOR = 0x800CC2D0 + 3 * 0x32C
PAGE = 0x800BE9C0
MASK = 0xFFFFFFFF
COUNTS = {0x1506196C: 2, 0x15031070: 4, 0x1502D54C: 2, 0x1502D630: 3,
          0x1502CC34: 14, 0x150832AC: 1, 0x1515E544: 5, 0x1515D914: 14,
          0x1510D0EC: 4, 0x15035D6C: 5}


def compile_owner():
    target = 'build/' + OWNER + '.o'
    plan = subprocess.check_output(
        ['make', '--no-print-directory', '-n', '-B', '-o', 'Makefile', target],
        cwd=PROJECT, text=True, stderr=subprocess.PIPE)
    cmd, = [shlex.split(line) for line in plan.splitlines() if line.startswith('../ido/')]
    with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as work:
        obj = Path(work).relative_to(PROJECT) / 'node.o'
        cmd = cmd[:cmd.index('-o')] + ['-o', str(obj), OWNER]
        assert not any(c.isspace() for arg in cmd for c in arg)
        subprocess.run(cmd, cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


def cases():
    # enabled, matrices, mode, light bits, node override, global, buffer
    # (0 missing, 1 cached, 2 allocated), packed count, actor type, list count
    yield (0, 1, 0, 12, 0, 1, 1, 1, 0, 2)
    yield (1, 0, 0, 12, 0, 1, 1, 1, 0, 2)
    for i in range(192):
        yield (1, 1, i & 1, (i >> 1 & 3) * 4, i >> 3 & 1, i >> 4 & 1,
               i // 32 % 3, (0, 0x81, 255)[i % 3], 5 if i % 5 == 0 else 3,
               (0, 1, 4, 9, 33, 255, 2)[i % 7])


class NodeMachine(FactoryOracle):
    def __init__(self, words, case, seed):
        enabled, matrices, mode, bits, override, global_light, buffer, count, kind, lists = case
        assert not STACK - 512 <= LISTS < STACK + 128
        self.phase = 8 * (seed & 1)
        self.viewport = (seed // 3) % 4
        self.page = seed % 2
        self.matrices = matrices
        self.buffer = buffer
        self.alpha = (255, 127, 0, 254)[seed % 4]
        self.scale = (255, 128, 0, 254, 255)[seed % 5]
        self.fog = (seed // 2) & 1
        self.ids = [0xF012 if seed & 1 else 0, 0x8013 if seed & 2 else 0]
        self.capacity = (0, 9, 11, 12, 13, 2048)[seed % 6]
        self.light = ACTOR + 0x304 + self.viewport * 4
        m = {STACK + i: (i * 17 + seed * 13) & 255 for i in range(-512, 128)}
        put(m, STACK + self.phase + 16, mode)
        for base, size in ((ACTOR, 0x32C), (NODE, 96), (OUT - 8, 2304)):
            m.update({base + i: 0 for i in range(size)})
        put(m, 0x800B0DF0, SETTINGS)
        put(m, SETTINGS + 0x3E, self.fog, 2)
        put(m, 0x800DCD7C, global_light)
        put(m, 0x800DD2E4, 0x11223344)
        m[PAGE] = self.page
        put(m, 0x800BE9C8 + 4 * self.page, OUT)
        put(m, 0x800BEBA4, self.capacity)
        m[NODE + 3], m[NODE + 4], m[NODE + 5] = self.alpha, override, enabled
        m[NODE + 19], m[NODE + 20] = 0xA5, lists
        put(m, NODE + 24, self.ids[0], 2)
        put(m, NODE + 26, self.ids[1], 2)
        put(m, NODE + 36, LISTS)
        put(m, NODE + 40 + self.page * 4, 0x01020304)
        for i in range(lists):
            put(m, LISTS + 4 * i, 0x06000000 + i * 8)
        m[ACTOR + 5], m[ACTOR + 0x66] = kind, bits
        m[ACTOR + 0x301], m[ACTOR + 0x302] = 253, count
        m[ACTOR + 0x2FD] = (seed >> 1) & 1
        put(m, ACTOR + 0x184, 0x81)
        put(m, ACTOR + 0x314, 0x70000)
        put(m, self.light, 0x90000 if buffer == 1 else 0)
        for i, x in enumerate((-1.75, 2.5, -123.125)):
            put(m, ACTOR + 20 + 4 * i, struct.unpack('>I', struct.pack('>f', x))[0])
        super().__init__(words, m, self, entry=ENTRY, s={}, connected={},
                         arguments=(OUT, NODE, ACTOR, self.viewport))

    def record_call(self, target):
        args = tuple(x & MASK for x in self.arguments(COUNTS[target]))
        self.calls.append((target, args))

    def hook(self, target):
        a = self.calls[-1][1]
        m = self.memory
        value = 0xDEADBEEF
        frame = STACK + self.phase - 280
        assert self.r[29] == frame
        if target == 0x1506196C:
            assert a == (ACTOR, self.viewport)
            value = self.scale
        elif target == 0x15031070:
            assert a == (NODE, ACTOR, frame + 276, frame + 272)
            put(m, a[2], 0x12345678)
            put(m, a[3], 0x89ABCDEF)
            value = self.matrices
        elif target == 0x1502D54C:
            assert a == (3, frame + 188)
            put(m, a[1] + 12, 0x77)
        elif target == 0x1502D630:
            assert a == (ACTOR, frame + 188, self.viewport)
            put(m, a[1] + 12, 0x99)
        elif target == 0x1502CC34:
            alpha = self.alpha if self.scale == 255 else self.alpha * self.scale >> 8
            assert a[:4] == (ACTOR, self.viewport, alpha, frame + 188)
            assert a[4:] == tuple(frame + i for i in range(248, 211, -4))
            assert read(m, a[3] + 12) == (0x99 if self.fog else 255)
            for i, p in enumerate(a[4:]):
                put(m, p, 0x101 + i)
        elif target == 0x150832AC:
            assert a == (ACTOR,) and not read(m, self.light)
            if self.buffer == 2:
                put(m, self.light, 0x90000)
        elif target == 0x1515E544:
            assert a[1:] == (0x90000, 253, m[ACTOR + 0x302], 0x70000 + self.page * 8)
            value = a[0] + 8
        elif target == 0x1515D914:
            flags = 10 if self.buffer == 2 or m[ACTOR + 0x2FD] else 2
            assert a[1:] == (self.viewport, MASK, 2, (-123) & MASK, 0x81, 0x90000, 253,
                             0x70000 + self.page * 8, ACTOR + 0x302, 2, ACTOR + 0x1DD,
                             flags, 0x800D9E28)
            value = a[0] + 16
        elif target == 0x1510D0EC:
            assert a[1:] == (frame + 260, 62, 0)
            put(m, a[1], 42)
            value = 0xA0000000 | a[0]
        elif target == 0x15035D6C:
            assert a[1:] == (NODE, 260, 261, 262)
            value = a[0] + 24
        for i in range(4):
            put(m, frame + i * 4, 0xB5000000 + i)
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xA5000000 + reg
        self.f[:20] = [0xA5000000 + i for i in range(20)]
        self.hi, self.lo, self.r[2] = 0xA5000010, 0xA5000011, value

class SceneNodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.retail = struct.unpack_from('>474I', cls.rom, 0x5E674)
        cls.image = (PROJECT / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.raw = compile_owner()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))

    def test_linked_slot_and_caller_sites(self):
        self.assertEqual(self.symbols[NAME], ENTRY)
        padded = payload(PROJECT / ('build/' + OWNER + '.o'), NAME)
        self.assertEqual(self.raw[1], padded[1])
        self.assertEqual(len(padded[1]), 41)
        self.assertEqual(tuple(bound_blob(*padded, self.symbols)), self.retail)
        with (PROJECT / 'retail_word_patches.us.csv').open(newline='') as f:
            guards = [r for r in csv.DictReader(f) if r['function'] == NAME]
        slots = [185, 192, 193, 226, 233]
        self.assertEqual(len(guards), 5)
        self.assertEqual(len(self.words), 474)
        self.assertEqual([i for i, w in enumerate(self.words) if w != self.retail[i]], slots)
        for i in slots:
            self.assertEqual(self.words[i] >> 21 & 31, 29)
            self.assertEqual(self.words[i] & 0xFFFF, 136)
            self.assertEqual(self.retail[i], self.words[i] - 56)
        for start, end in ((0x15030E08, 0x15030F94), (0x15030F94, 0x15031070),
                           (ENTRY, 0x1503192C)):
            off = elf_slot_offset(self.image, start, end - start)
            pos = start - 0x15000000 + 0x2D4B0
            self.assertEqual(self.image[off:off + end - start], self.rom[pos:pos + end - start])
        for site in (0x15030F48, 0x15031030):
            off = elf_slot_offset(self.image, site, 4)
            self.assertEqual(struct.unpack_from('>I', self.image, off)[0],
                             0x0C000000 | (ENTRY >> 2 & 0x3FFFFFF))

    def observe(self, words, case, seed):
        machine = NodeMachine(words, case, seed)
        saved, floats = machine.r[:], machine.f[:]
        machine.run()
        for reg in (*range(16, 24), 28, 29, 30, 31):
            self.assertEqual(machine.r[reg], saved[reg])
        self.assertEqual(machine.f[20:], floats[20:])
        public = [e for e in machine.trace if not STACK - 512 <= e[1] < STACK + 128]
        memory = {p: v for p, v in machine.memory.items() if not STACK - 512 <= p < STACK + 128}
        return (machine.r[2], machine.calls, public, memory), set(machine.visits)

    def test_guest_packets_and_helper_abi(self):
        visited = set()
        for seed, case in enumerate(cases()):
            with self.subTest(seed=seed):
                expected, covered = self.observe(self.retail, case, seed)
                got, pcs = self.observe(self.words, case, seed)
                self.assertEqual(pcs, covered)
                self.assertEqual(got, expected)
                visited.update(covered)
        # Both outcomes of the final rollback skip the redundant cursor copy.
        self.assertEqual(set(range(ENTRY, ENTRY + 1896, 4)) - visited, {ENTRY + 467 * 4})

    def test_segment_alias(self):
        # Pipe sync overwrites the page pointer before segment 1 reads it.
        case = list(cases())[4]
        streams = []
        for words in (self.retail, self.words):
            m = NodeMachine(words, case, 4)
            address = NODE + 40
            m.memory.update({address + i: 0 for i in range(256)})
            put(m.memory, address, 0x01020304)
            put(m.memory, 0x800BE9C8, address)
            m.r[4] = address
            m.run()
            self.assertIn(('R', address, 4, 0xE7000000), m.trace)
            streams.append([e for e in m.trace if NODE <= e[1] < address + 256])
        self.assertEqual(*streams)

    def test_negative_controls(self):
        samples = list(cases())
        for index, bit, seed in ((23, 4, 3), (192, 4, 72), (225, 1, 40),
                                 (319, 1, 3), (406, 1, 2), (463, 1 << 26, 7)):
            case = samples[seed]
            expected, pcs = self.observe(self.words, case, seed)
            self.assertTrue(ENTRY + index * 4 in pcs, index)
            bad = list(self.words)
            bad[index] ^= bit
            with self.subTest(index=index), self.assertRaises((AssertionError, KeyError)):
                got, _ = self.observe(bad, case, seed)
                self.assertEqual(got, expected)

    def test_native_32bit_commands(self):
        # Compute complete expected command buffers independently from the original guest.
        samples = []
        for seed, case in enumerate(cases()):
            m = NodeMachine(self.retail, case, seed)
            m.run()
            values = [*case, m.viewport, m.page, m.alpha, m.scale, m.fog, *m.ids, m.capacity,
                      m.memory[ACTOR + 0x2FD], (m.r[2] - OUT) // 8]
            samples.append('{' + ','.join(map(str, values)) + ',{' +
                           ','.join(hex(read(m.memory, OUT + 4 * i)) for i in range(560)) + '}}')
        code = (PROJECT / OWNER).read_text()
        body = code[code.index('extern Gfx D_80082FC0[], D_80083140[];'):code.index('void func_1503192C(s32 arg0')]
        text = r'''
#include <ultra64.h>
u8 D_800BE9C0, D_800CC2D0[26 * 0x32C] __attribute__((aligned(8)));
u8 D_800D9E28[64], D_800DD2E4[3] = {0x11, 0x22, 0x33};
u8 node[96] __attribute__((aligned(8))), settings[64] __attribute__((aligned(8)));
u8 *D_800B0DF0 = settings, trail[16], lights[64];
Gfx D_80082FC0[1], D_80083140[1], *D_800BE9C8[2], buffer[288], *lists[256];
s32 D_800DCD7C, D_800BEBA4;
const struct Sample {
    int enabled, matrices, mode, bits, override, global, data, count, kind, lists;
    int view, page, alpha, scale, fog, id6, id7, limit, flagged, end;
    u32 words[560];
} samples[] = {
''' + ',\n'.join(samples) + r'''
};
const struct Sample *sample;
static int failed;
s32 func_1506196C(u8 *actor, s32 view) { return sample->scale; }
s32 func_15031070(u8 *n, u8 *a, Mtx **p, Mtx **s) {
    *p = (Mtx *)0x12345678;
    *s = (Mtx *)0x89ABCDEF;
    return sample->matrices;
}
''' + body + r'''
void func_1502D54C(s32 slot, s32 *p) {
    if (slot != 3) failed = 1;
    p[3] = 0x77;
}
void func_1502D630(u8 *actor, s32 *p, s32 view) {
    if (actor != D_800CC2D0 + 3 * 0x32C || view != sample->view) failed = 2;
    p[3] = 0x99;
}
void func_1502CC34(u8 *actor, s32 view, s32 alpha, s32 *p, s32 *r, s32 *g, s32 *b,
                  s32 *x, s32 *y, s32 *z, s32 *f, s32 *h, s32 *i, s32 *a) {
    if (p[3] != (sample->fog ? 0x99 : 255)) failed = 3;
    *r = 257; *g = 258; *b = 259;
    *x = 260; *y = 261; *z = 262;
    *f = 263; *h = 264; *i = 265; *a = 266;
}
void func_150832AC(u8 *a) {
    if (sample->data == 2) *(u8 **)(a + 0x304 + 4 * sample->view) = lights;
}
Gfx *func_1515E544(Gfx *p, s32 data, u8 capacity, u8 count, u8 *tail) {
    if (data != (s32)lights || count != sample->count || capacity != 253 ||
        tail != trail + 8 * sample->page || sample->data != 1) failed = 4;
    return p + 1;
}
Gfx *func_1515D914(Gfx *p, s32 view, s32 x, s32 y, s32 z, s32 mode, u8 *data,
                   s32 capacity, u8 *tail, u8 *count, s32 channels, u8 *history,
                   s32 flags, u8 **nodes) {
    if (view != sample->view || x != -1 || y != 2 || z != -123 || mode != 129 ||
        data != lights || capacity != 253 || tail != trail + sample->page * 8 ||
        *count != sample->count || channels != 2 || nodes != (u8 **)D_800D9E28 ||
        flags != (sample->data == 2 || sample->flagged ? 10 : 2)) failed = 5;
    return p + 2;
}
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    if (priority != 62 || retain) failed = 6;
    *extent = 42;
    return 0xA0000000 | id;
}
Gfx *func_15035D6C(Gfx *p, struct ProjectionDisplayDescriptor61D10 *n, s32 x, s32 y, s32 z) {
    if ((u8 *)n != node || x != 260 || y != 261 || z != 262) failed = 7;
    return p + 3;
}
int run(void) {
    u8 *actor = D_800CC2D0 + 3 * 0x32C;
    for (int i = 0; i < 256; i++) lists[i] = (Gfx *)(0x06000000 + 8 * i);
    for (sample = samples; sample < samples + sizeof(samples) / sizeof(*sample); sample++) {
        const struct Sample *s = sample;
        for (int i = 0; i < 288; i++) buffer[i].words.w0 = buffer[i].words.w1 = 0;
        D_800BE9C0 = s->page;
        D_800DCD7C = s->global;
        D_800BEBA4 = s->limit;
        D_800BE9C8[s->page] = buffer;
        *(s16 *)(settings + 62) = s->fog;
        node[3] = s->alpha; node[4] = s->override; node[5] = s->enabled;
        node[19] = 0xA5; node[20] = s->lists;
        *(u16 *)(node + 24) = s->id6;
        *(u16 *)(node + 26) = s->id7;
        *(Gfx ***)(node + 36) = lists;
        *(u8 **)(node + 40 + s->page * 4) = (u8 *)0x01020304;
        actor[5] = s->kind; actor[0x66] = s->bits; actor[0x2FD] = s->flagged;
        actor[0x301] = 253; actor[0x302] = s->count;
        *(f32 *)(actor + 20) = -1.75f;
        *(f32 *)(actor + 24) = 2.5f;
        *(f32 *)(actor + 28) = -123.125f;
        *(s32 *)(actor + 0x184) = 129;
        *(u8 **)(actor + 0x304 + 4 * s->view) = s->data == 1 ? lights : 0;
        *(u8 **)(actor + 0x314) = trail;
        if (func_150311C4(buffer, node, actor, s->view, s->mode) != buffer + s->end) return 8;
        if (failed) return failed;
        for (int i = 0; i < 288; i++) {
            u32 b = buffer[i].words.w1;
            if (b == (u32)D_80082FC0) b = 0x80082FC0;
            if (b == (u32)D_80083140) b = 0x80083140;
            if (buffer[i].words.w0 != (i < 280 ? s->words[i * 2] : 0)) return 9;
            if (b != (i < 280 ? s->words[i * 2 + 1] : 0)) return 10;
        }
    }
    return 0;
}
''' + START
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'node.c'
            source.write_text(text)
            for option in ('-O0', '-O2'):
                exe = source.with_suffix('')
                cmd = native_command(option) + ['-fno-strict-aliasing', str(source), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=PROJECT.parent, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1200])
                subprocess.run([exe], check=True, timeout=20)
