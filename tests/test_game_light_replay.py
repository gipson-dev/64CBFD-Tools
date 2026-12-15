"""Per-view light packet replay at 0x1515E544, including the page-byte alias."""

import csv
import re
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
from tools.tests.test_game_dual_matrix_emitter import sdk_macro
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_row_destination_fill import START


PROJECT = Path(__file__).resolve().parents[2] / 'conker'
ROM = PROJECT / 'conker.us.bin'
OWNER = 'src/game/generated_18A8F0.c'
NAME = 'func_1515E544'
ENTRY = 0x1515E544
PAGE = 0x800BE9C0
FIXED = 0x800DCD40
OUTPUT = 0x60020
MASK = 0xFFFFFFFF


def cases():
    for count in range(256):
        for stride, page in ((0, 0), (1, 1), (7, 128), (255, 255)):
            yield count, stride, page, 0x80400000, 0x80412000
    for stride in range(256):
        for count in (0, 1, 2, 5, 7, 127, 128, 255):
            yield count, stride, (stride * 73 + 19) & 255, 0x80400000, 0x80412000
    for base in (0, 1, 0xFFFF, 0x7FFF8000, 0x7FFFFFFF, 0x80000000,
                 0x8000FFFF, 0xFFFFFFF0, MASK):
        for count in (0, 1, 2, 3, 6, 127, 128, 129, 130, 255):
            yield count, 255, 255, base, base ^ 0x89ABCDEF


def model(memory, out, packed, stride, base, tail):
    """Store each header before reloading the current page, even for aliased output."""
    trace = []

    def word(address, value):
        put(memory, address, value & MASK)
        trace.append(('W', address, 4, value & MASK))

    def packet(index, slot, address=None):
        nonlocal out
        word(out, 0xDC28000A | ((slot * 6 & 255) << 8))
        if address is None:
            page = memory[PAGE]
            trace.append(('R', PAGE, 1, page))
            address = base + (page * stride + index) * 48
        word(out + 4, address)
        out += 8

    total, fixed = packed & 127, packed >> 7
    word(out, 0xDB020000)
    word(out + 4, total * 48)
    out += 8
    dynamic = max(0, total - fixed - 1)
    for i in range(dynamic):
        packet(i, i + 2)
    if fixed:
        packet(None, dynamic + 2, FIXED)
    packet(dynamic, dynamic + fixed + 2)
    packet(None, dynamic + fixed + 3, tail)
    return out, trace


class Replay(FactoryOracle):
    def __init__(self, words, memory, arguments, phase):
        self.phase = phase
        super().__init__(words, memory, self, entry=ENTRY, s={}, connected={}, arguments=arguments)

    def hook(self, target):
        raise AssertionError(f'Unexpected call to {target:#x}')


def compile_replay():
    """Use the normal-unroll compilation from the actual owner recipe, before padding."""
    target = 'build/' + OWNER + '.o'
    plan = subprocess.check_output(
        ['make', '--no-print-directory', '-n', '-B', '-o', 'Makefile', target],
        cwd=PROJECT, text=True, stderr=subprocess.PIPE)
    lines = [shlex.split(line) for line in plan.replace('\\\n', '').splitlines()]
    preprocess, = [r for r in lines if '>' in r and OWNER in r]
    compile_cmd, = [r for r in lines if r and r[0].endswith('/cc')
                    and target + '.unrolled.compact' in r]
    with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as work:
        source = Path(work).relative_to(PROJECT) / 'replay.c'
        obj = source.with_suffix('.o')
        with (PROJECT / source).open('wb') as output:
            subprocess.run(preprocess[:preprocess.index('>')], cwd=PROJECT, stdout=output, check=True)
        subprocess.run(compile_cmd[:compile_cmd.index('-o')] + ['-o', obj, source],
                       cwd=PROJECT, check=True)
        return payload(PROJECT / obj, NAME)


class LightReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.retail = struct.unpack_from('>209I', cls.rom, 0x18B9F4)
        cls.image = (PROJECT / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.image) if n}
        cls.raw = compile_replay()
        cls.words = tuple(bound_blob(*cls.raw, cls.symbols))

    def test_unguarded_owner_and_linked_slot(self):
        self.assertEqual(self.symbols[NAME], ENTRY)
        self.assertEqual(self.symbols['D_800BE9C0'], PAGE)
        self.assertEqual(self.symbols['D_800DCD40'], FIXED)
        self.assertEqual(self.raw, payload(PROJECT / ('build/' + OWNER + '.o'), NAME))
        self.assertEqual(self.words, self.retail)
        self.assertEqual(len(self.raw[1]), 8)
        offset = elf_slot_offset(self.image, ENTRY, 836)
        self.assertEqual(struct.unpack_from('>209I', self.image, offset), self.retail)
        with (PROJECT / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == NAME for r in csv.DictReader(f)))

    def replay(self, words, args, seed, out=OUTPUT):
        packed, stride, page, base, tail = args
        phase = 8 * (seed & 1)
        memory = {STACK + i: (17 * i + 13 * seed + 0xA5) & 255 for i in range(-512, 1024)}
        memory.update({out - 16 + i: (29 * i + 11 * seed + 90) & 255 for i in range(1056)})
        memory.update({PAGE - 16 + i: (23 * i + 19 * seed + 85) & 255 for i in range(33)})
        memory[PAGE] = page
        put(memory, STACK + phase + 16, tail)
        expected = memory.copy()
        end, trace = model(expected, out, packed, stride, base, tail)
        machine = Replay(words, memory, (out, base, stride, packed), phase)
        saved, floats = machine.r[:], machine.f[:]
        machine.run()
        self.assertEqual(machine.r[2], end)
        self.assertFalse(machine.calls)
        for reg in (*range(16, 24), 28, 29, 30, 31):
            self.assertEqual(machine.r[reg], saved[reg])
        self.assertEqual(machine.f, floats)
        public = [e for e in machine.trace if not STACK - 512 <= e[1] < STACK + 1024]
        self.assertEqual(public, trace)
        self.assertTrue(all(machine.memory[a] == value for a, value in expected.items()
                            if not STACK - 512 <= a < STACK + 1024))
        return machine.visits

    def test_command_stream_and_alias(self):
        visited = set()
        for seed, args in enumerate(cases()):
            visited.update(self.replay(self.words, args, seed))
        self.assertEqual(seed + 1, 3162)
        self.assertEqual(visited, set(range(ENTRY, ENTRY + 836, 4)))
        self.replay(self.words, (6, 1, 1, 0x80400000, 0x80412000), 0, PAGE - 8)

    def test_negative_controls(self):
        for index, bit, count in ((9, 64, 127), (15, 1, 6), (39, 1, 6),
                                  (163, 4, 255), (28, 1 << 26, 6)):
            args = count, 7, 1, 0x80400000, 0x80412000
            self.assertIn(ENTRY + index * 4, self.replay(self.words, args, 0))
            bad = list(self.words)
            bad[index] ^= bit
            with self.subTest(index=index), self.assertRaises(AssertionError):
                self.replay(bad, args, 0)

    def test_original_call_sites(self):
        # Two callers are still placeholders. Exercise those sites from the ROM
        # until their implementations are available in the linked image.
        callers = (0x15031548, 0x15036AF0, 0x1510BEDC, 0x15113688, 0x151463A0, 0x151463EC)
        for pc in callers:
            with self.subTest(pc=hex(pc)):
                site = struct.unpack_from('>17I', self.rom, pc - 0x15000000 + 0x2D4B0 - 60)
                self.assertEqual(site[-2], 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))
                self.assertTrue(any(w & 0xFFE0FFFF == 0xAFA00010 for w in site))
                self.assertTrue(any(w & 0xFC1F0000 == 0x90060000 for w in site))
                if pc in callers[2:]:
                    offset = elf_slot_offset(self.image, pc - 60, 68)
                    self.assertEqual(struct.unpack_from('>17I', self.image, offset), site)

    def test_native_32bit_packets(self):
        gbi = (PROJECT / 'include/2.0L/PR/gbi.h').read_text()
        mbi = (PROJECT / 'include/2.0L/PR/mbi.h').read_text()
        sdk = sdk_macro(mbi, '_SHIFTL')
        for name in ('G_MOVEWORD', 'G_MW_NUMLIGHT', 'G_MWO_NUMLIGHT', 'gDma1p', 'gMoveWd',
                     'NUML', 'gSPNumLights', 'G_MOVEMEM', 'G_MV_LIGHT', 'gDma2p'):
            sdk += sdk_macro(gbi, name)
        source = (PROJECT / OWNER).read_text()
        body = re.search(r'Gfx \*func_1515E544\([^{}]+\) \{\n.*?\n\}', source, re.S).group()
        samples = ',\n'.join('{%d,%d,%d,0x%08XU,0x%08XU}' % row for row in cases())
        fixture = r'''
typedef unsigned char u8;
typedef int s32;
typedef unsigned int u32;
typedef struct { struct { u32 w0, w1; } words; } Gfx;
u8 D_800BE9C0, D_800DCD40[48];
''' + sdk + body + r'''
static const struct Sample { u8 packed, stride, page; u32 base, tail; } samples[] = {
''' + samples + r'''
};
static Gfx buffer[132];

int run(void) {
    for (u32 k = 0; k < sizeof(samples) / sizeof(samples[0]); k++) {
        const struct Sample *s = &samples[k];
        int n = s->packed & 127, fixed = s->packed >> 7;
        int lights = n > fixed ? n - fixed : 1;
        int packets = 2 + fixed + lights;
        Gfx *first = buffer + 1;
        for (int i = 0; i < 132; i++) {
            buffer[i].words.w0 = 0x01234567;
            buffer[i].words.w1 = 0x89ABCDEF;
        }
        D_800BE9C0 = s->page;
        Gfx *end = func_1515E544(first, (s32)s->base, s->stride, s->packed, (u8 *)s->tail);
        if (end != first + packets || D_800BE9C0 != s->page) return 1;
        if (first->words.w0 != 0xDB020000 || first->words.w1 != 48U * n) return 2;
        for (int i = 1, record = 0; i < packets; i++) {
            u32 cmd = 0xDC28000A | ((((i + 1) * 6) & 255) << 8);
            u32 addr;
            if (i == packets - 1) addr = s->tail;
            else if (fixed && i == packets - 3) addr = (u32)D_800DCD40;
            else addr = s->base + (s->page * s->stride + record++) * 48U;
            if (first[i].words.w0 != cmd || first[i].words.w1 != addr) return 3;
        }
        for (int i = 0; i < 132; i++) {
            if (i > 0 && i <= packets) continue;
            if (buffer[i].words.w0 != 0x01234567 || buffer[i].words.w1 != 0x89ABCDEF) return 4;
        }
    }
    return 0;
}
''' + START
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'native.c'
            binary = Path(work) / 'native'
            source.write_text(fixture)
            subprocess.run(['cc', '-m32', '-O2', '-std=c99', '-ffreestanding', '-nostdlib',
                            '-static', '-fno-pie', '-no-pie', '-fno-stack-protector', '-Wall',
                            '-Wextra', '-Werror', source, '-o', binary], check=True)
            subprocess.run([binary], check=True, timeout=15)


if __name__ == '__main__':
    unittest.main()
