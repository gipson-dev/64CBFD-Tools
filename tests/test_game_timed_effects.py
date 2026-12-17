"""Slot 75 code, dispatcher binding, countdown behavior and SDK32 source."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_timed_effects as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_DC6B0.c'
NAME = 'func_150AF7C4'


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
        expected, calls, observations, _ = g.reference(g.fixture(case), case)
        start = len(steps)
        for (target, args), (header, ticks, payload, _) in zip(calls, observations, strict=True):
            header = native_bytes(header, halfwords=(14, 40, 42))
            if target == g.FACTORY:
                packet = dict(zip(g.FIELDS, payload, strict=True))
                fields = [packet.get(i, 0) for i in range(69)]
                payload = native_bytes(fields, (0, 4, 8, 12, *range(36, 64, 4)), (18, 20, 22, 24))
                payload = [payload[i] for i in g.FIELDS]
            elif target == g.COPY:
                payload = native_bytes(payload, range(0, 16, 4))
            params = args[1:] if target == g.FACTORY else ()
            steps.append(initializer((target, ticks, initializer(header), initializer(params or [0]),
                                      initializer(payload or [0]))))
        final = native_bytes([expected[g.RECORD+i] for i in range(48)], halfwords=(14, 40, 42))
        rows.append(initializer((case.first, case.second, case.lifetime, case.timestep,
                                 case.mode, case.allocation_mask, case.resource, start, len(calls),
                                 initializer(case.float_draws), initializer(case.integer_draws),
                                 initializer(final))))
    data = """
typedef struct {
    u32 target, ticks;
    u8 header[48];
    u32 params[6];
    u8 payload[66];
} Step;
typedef struct {
    s32 first, second, life, ticks;
    u32 mode, mask, resource, start, count, floats[8], integers[8];
    u8 final[48];
} Row;
"""
    data += 'static const Step steps[] = ' + initializer(steps) + ';\n'
    data += 'static const Row rows[] = ' + initializer(rows) + ';\n'
    data += 'static const u8 fields[] = ' + initializer(g.FIELDS) + ';\n'
    return len(rows), data


HEADER = """#include <ultra64.h>
#include "structs.h"
#include <string.h>
f32 func_150ADA68(void);
u32 func_150ADA20(void);
"""

HARNESS = """
typedef struct { struct260 header; u32 gap; s16 timers[2]; u32 tail; } Record;
typedef char sizes[sizeof(Record)==48 && sizeof(struct260)==36 &&
                   sizeof(TimedEffectDescriptorDC6B0)==88 && sizeof(TimedEffectMotionDC6B0)==16 ? 1 : -1];
static Record rec;
static u8 out[2][128];
static const Row *row;
static u32 pos, draws, integers, effects, bad;
s32 D_800BE9E4;

static const Step *observe(u32 target) {
    const Step *s = &steps[row->start + (pos < row->count ? pos : 0)];
    u32 i;
    if (++pos > row->count || s->target != target || s->ticks != (u32)D_800BE9E4) bad = 1;
    for (i = 0; i < sizeof(rec); ++i)
        if (((u8 *)&rec)[i] != s->header[i]) bad = 1;
    return s;
}

f32 func_150ADA68(void) {
    union { u32 word; f32 number; } value;
    observe(0x150ADA68);
    value.word = row->floats[draws++ % 8];
    return value.number;
}

u32 func_150ADA20(void) {
    observe(0x150ADA20);
    ++integers;
    if (row->mode & 8) {
        ((u8 *)&rec)[12] = 0xAB + integers;
        ((u8 *)&rec)[1] = 0xCD ^ integers;
    }
    return row->integers[(integers-1) % 8];
}

u8 func_151D8E6C(void) {
    observe(0x151D8E6C);
    return row->resource;
}

void *func_1515548C(u8 *d, s32 callback, s32 *pair, s32 count, s32 extra, u8 slot, s32 context) {
    const Step *s = observe(0x1515548C);
    u32 i, params[6] = {callback, (u32)pair, count, extra, slot, context};
    for (i = 0; i < 6; ++i) if (s->params[i] != params[i]) bad = 1;
    for (i = 0; i < sizeof(fields); ++i) if (d[fields[i]] != s->payload[i]) bad = 1;
    if ((row->mode & 1) && !effects) {
        D_800BE9E4 = 5;
        rec.timers[1] = 4;
        rec.header.unkE = 3;
    }
    i = effects++;
    return i < 2 && (row->mask & (1u << i)) ? out[i] : 0;
}

void *memcpy(void *dest, const void *src, size_t size) {
    const Step *s = observe(0x10022EC0);
    u32 i;
    if (size != 16 || dest != &out[0][112]) bad = 1;
    for (i = 0; i < 16; ++i) if (((const u8 *)src)[i] != s->payload[i]) bad = 1;
    return dest;
}

static int run(void) {
    u32 i, j;
    for (i = 0; i < sizeof(rows)/sizeof(rows[0]); ++i) {
        row = rows + i;
        pos = draws = integers = effects = bad = 0;
        for (j = 0; j < sizeof(rec); ++j) ((u8 *)&rec)[j] = 0xA5;
        ((u8 *)&rec)[12] = 0xAB;
        ((u8 *)&rec)[1] = 0xCD;
        rec.timers[0] = row->first;
        rec.timers[1] = row->second;
        rec.header.unkE = row->life;
        D_800BE9E4 = row->ticks;
        func_150AF7C4(&rec.header);
        for (j = 0; j < sizeof(rec); ++j) if (((u8 *)&rec)[j] != row->final[j]) bad = 1;
        if (bad || pos != row->count) return 1;
    }
    return 0;
}
"""


def selected(source):
    begin = source.index('extern s32 D_800BE9E4;')
    end = source.index('\n}', source.index('void func_150AF7C4(')) + 2
    return source[begin:end]


def execute(source, data, opt, root=ROOT):
    with tempfile.TemporaryDirectory() as temp:
        src, exe = Path(temp) / 'slot75.c', Path(temp) / 'slot75'
        src.write_text(HEADER + selected(source) + '\n' + data + HARNESS + START)
        cmd = native_command(opt) + ['-fstrict-aliasing', '-mstackrealign', '-mincoming-stack-boundary=2', str(src), '-o', str(exe)]
        result = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr[:1200]
        return subprocess.run([str(exe)], timeout=10).returncode


class TimedEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.elf = (C / 'build/conker.us.elf').read_bytes()
        cls.words = list(struct.unpack_from('>268I', cls.rom, 0xDCC74))

    def test_linked(self):
        def linked(addr, size):
            start = elf_slot_offset(self.elf, addr, size)
            return self.elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1072), self.rom[0xDCC74:0xDD0A4])
        self.assertEqual(linked(0x8009F7D0, 8), struct.pack('>ff', 3.1415927, .268))
        self.assertEqual(linked(0x8008A4E8 + 75*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 28)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(row['function'] == NAME for row in csv.DictReader(ledger)))

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        self.assertTrue(all(g.ENTRY + 4*i in visited for i in range(268)))

    def test_native(self):
        count, data = vectors()
        self.assertEqual(count, 265)
        for opt in ('-O0', '-O2', '-O3'):
            self.assertEqual(execute((C / SOURCE).read_text(), data, opt), 0, opt)
