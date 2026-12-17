"""Slot 44 segment motion, dispatcher binding and SDK32 source."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_segment_emitter as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_117490.c'
NAME = 'func_150EAB10'


def initializer(values):
    return '{' + ','.join(str(v) for v in values) + '}'


def native_bytes(data, words=(), halfwords=()):
    """Translate only the multibyte SDK fields for the little-endian test process."""
    result = list(data)
    for width, offsets in ((4, words), (2, halfwords)):
        for start in offsets:
            result[start:start+width] = reversed(result[start:start+width])
    return result


def vectors():
    steps, rows = [], []
    for case in g.cases():
        if case.fcsr:
            continue
        initial = g.fixture(case)
        expected, calls, observations, _ = g.reference(initial, case)
        start = len(steps)
        for (target, args), (level, payload, _) in zip(calls, observations, strict=True):
            params = []
            if target == g.FACTORY:
                header, coords = payload
                payload = native_bytes(header, halfwords=(2,))
                params = [*coords, *args[2:]]
            elif target == g.COPY:
                motion = dict(zip(g.MOTION_FIELDS, payload, strict=True))
                translated = native_bytes([motion.get(i, 0) for i in range(64)],
                                          (*range(0, 32, 4), 52, 60))
                payload = [translated[i] for i in g.MOTION_FIELDS]
                params = [(args[0]-g.OUTPUT-24)//96, args[2]]
            steps.append(initializer((target, level, initializer(params or [0]),
                                      initializer(payload or [0]))))
        state = [g.read(initial, g.STATE+i) for i in range(0, 60, 4)]
        rows.append(initializer((case.mode, case.allocation_mask, start, len(calls),
                                 initializer(state), g.read(initial, g.STEP),
                                 initializer(case.float_draws), initializer(case.integer_draws),
                                 len(case.integer_draws), g.read(expected, g.STATE+48))))
    data = """
typedef struct {
    u32 target, level, params[12];
    u8 payload[42];
} Step;
typedef struct {
    u32 mode, mask, start, count, state[15], timestep, floats[7], integers[3], n, final;
} Row;
"""
    data += 'static const Step steps[] = ' + initializer(steps) + ';\n'
    data += 'static const Row rows[] = ' + initializer(rows) + ';\n'
    data += 'static const u8 fields[] = ' + initializer(g.MOTION_FIELDS) + ';\n'
    return len(rows), data


HEADER = """#include <ultra64.h>
#include <string.h>
#include "structs.h"
"""

HARNESS = """
typedef struct { struct260 header; u32 gap; SegmentEmitter117490 state; } Record;
#define OFF(T, field) __builtin_offsetof(T, field)
typedef char sizes[sizeof(Record)==104 && OFF(Record, state)==40 &&
                   sizeof(SegmentMotion117490)==64 && sizeof(EffectMotion)==64 &&
                   OFF(SegmentMotion117490, result)==OFF(EffectMotion, result) &&
                   OFF(SegmentMotion117490, remaining)==24 &&
                   OFF(SegmentMotion117490, velocity)==8 && OFF(EffectMotion, dx)==8 ? 1 : -1];
static Record rec;
static u32 out[5][24];
static const Row *row;
static u32 pos, draws, integers, effects, bad;
f32 D_800BE9A4;

static u32 raw(f32 f) {
    union { f32 f; u32 u; } value = {f};
    return value.u;
}

static f32 number(u32 u) {
    union { u32 u; f32 f; } value = {u};
    return value.f;
}

static const Step *observe(u32 target) {
    const Step *s = &steps[row->start + (pos < row->count ? pos : 0)];
    if (++pos > row->count || s->target != target || s->level != raw(rec.state.accumulator)) bad = 1;
    return s;
}

f32 sqrtf(f32 value) {
    f32 result;
    __asm__("sqrtss %1, %0" : "=x"(result) : "x"(value));
    return result;
}

f32 func_150ADA68(void) {
    observe(0x150ADA68);
    if ((row->mode & 1) && !draws) {
        D_800BE9A4 = .75f;
        rec.state.accumulator = 2.5f;
    }
    return number(row->floats[draws++ % 7]);
}

s32 func_150ADA20(void) {
    observe(0x150ADA20);
    if (row->mode & 2) {
        rec.state.height = 8.5f;
        rec.state.red = 0xAA;
        rec.state.green = 0xBB;
        rec.state.blue = 0xCC;
        rec.state.alpha = 0xDD;
        rec.header.pad0[12] = 42;
    }
    return row->integers[integers++ % row->n];
}

struct225 *func_151602C0(Header *h, Header2 *p, s32 alpha, s32 red, s32 green, s32 blue,
                       u8 a6, u8 a7, s32 size, u8 priority, s32 context) {
    const Step *s = observe(0x151602C0);
    u32 params[12] = {p->unk0, p->unk4, p->unk8, alpha, red, green, blue,
                      a6, a7, size, priority, context};
    u32 i;
    for (i = 0; i < 12; ++i) if (s->params[i] != params[i]) bad = 1;
    for (i = 0; i < 5; ++i) if (((u8 *)h)[i] != s->payload[i]) bad = 1;
    if (row->mode & 4) ++h->unk1;
    i = effects++;
    return i < 5 && (row->mask & (1u << i)) ? (struct225 *)out[i] : 0;
}

void *memcpy(void *dest, const void *src, size_t size) {
    const Step *s = observe(0x10022EC0);
    u32 i;
    if (size != 64 || s->params[0] >= 5 || dest != (u8 *)out[s->params[0]]+24) bad = 1;
    for (i = 0; i < sizeof(fields); ++i)
        if (((const u8 *)src)[fields[i]] != s->payload[i]) bad = 1;
    if (row->mode & 8) rec.state.accumulator = 1.25f;
    return dest;
}

static int run(void) {
    u32 i, j;
    for (i = 0; i < sizeof(rows)/sizeof(rows[0]); ++i) {
        row = rows + i;
        pos = draws = integers = effects = bad = 0;
        rec.header.pad0[12] = 0xAB;
        rec.header.pad0[1] = 0xCD;
        for (j = 0; j < 60; ++j) ((u8 *)&rec.state)[j] = ((const u8 *)row->state)[j];
        rec.state.red = 0x10;
        rec.state.green = 0x20;
        rec.state.blue = 0x30;
        rec.state.alpha = 0xBF;
        D_800BE9A4 = number(row->timestep);
        func_150EAB10(&rec.header);
        if (bad || pos != row->count || raw(rec.state.accumulator) != row->final) return 1;
    }
    return 0;
}
"""


def selected(source):
    begin = source.index('extern f32 D_800BE9A4;')
    types = source[begin:source.index('extern u8 *D_800DBEF4;')]
    begin = source.index('typedef struct { f32 x, z; } EffectPoint117490;')
    end = source.index('\n}', source.index('void func_150EAB10(')) + 2
    return types + source[begin:end]


def execute(source, data, opt, root=ROOT):
    with tempfile.TemporaryDirectory() as temp:
        src, exe = Path(temp) / 'slot44.c', Path(temp) / 'slot44'
        src.write_text(HEADER + selected(source) + '\n' + data + HARNESS + START)
        cmd = native_command(opt) + ['-fstrict-aliasing', '-mstackrealign', '-mincoming-stack-boundary=2', str(src), '-o', str(exe)]
        result = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr[:1200]
        return subprocess.run([str(exe)], timeout=10).returncode


class SegmentEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.elf = (C / 'build/conker.us.elf').read_bytes()
        cls.words = list(struct.unpack_from('>197I', cls.rom, 0x117FC0))

    def test_linked(self):
        def linked(addr, size):
            start = elf_slot_offset(self.elf, addr, size)
            return self.elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 788), self.rom[0x117FC0:0x1182D4])
        self.assertEqual(linked(0x800A1460, 4), struct.pack('>f', -10000.))
        self.assertEqual(linked(0x8008A4E8 + 44*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 11)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(row['function'] == NAME for row in csv.DictReader(ledger)))

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        # BEQL loads the endpoint in its delay slot. The other path jumps over the duplicate load.
        self.assertEqual([i for i in range(197) if g.ENTRY+4*i not in visited], [120])
        self.assertEqual(self.words[113:115], [0x53200007, 0x8EC10000])
        self.assertEqual(self.words[118], 0x1000000B)
        self.assertEqual(self.words[120], self.words[114])

    def test_native(self):
        count, data = vectors()
        self.assertEqual(count, 154)
        for opt in ('-O0', '-O2', '-O3'):
            self.assertEqual(execute((C / SOURCE).read_text(), data, opt), 0, opt)
