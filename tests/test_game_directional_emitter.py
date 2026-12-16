"""Check the directional emitter's fractional count, draw order and factory ABI."""
import csv
import math
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, RECORD = 0x150E6B84, 0x220000
SIN, VECTOR, FLOAT, INT, EMIT, WRAP = (0x15047D60, 0x151436B4, 0x150ADA68,
                                      0x150ADA20, 0x150E5FD0, 0x15144528)
FRAME = STACK - 232
CASES = [(count, rate, delta, seed) for count, rate, delta in (
    (-1, 0, 1), (0, 1, 1), (.75, .5, .5), (1, 0, 0), (1, 1, 2**-23),
    (2, 0, 0), (3, 0, 2), (.5, .75, 4), (2.25, -1, .25), (.3, 2.1, 2.3))
    for seed in range(12)]


def single(x):
    return floating(bits(x))


def inputs(case):
    count, rate, delta, seed = case
    data = [1, -2, 3.75, -4, .125*seed, -seed-1, 1.7, -2.3, .3, rate, count, 7, 8, 9, -11]
    return list(map(bits, data)), bits(delta), seed-7, (0, 7, 23, 32767)[seed % 4]


def model(case):
    data, delta, life, spread = inputs(case)
    seed = case[-1]
    dt = floating(delta)
    x, y, elapsed, rate, count = map(floating, data[4:6]+data[8:11])
    count = single(count+single(rate*dt))
    events = []

    def call(target, result, *args):
        events.append((target, result, *args))

    if count > 1:
        inverse = single(1/count)
        elapsed = single(elapsed+dt)
        span = single(elapsed*inverse)
        dx, dy = [single(single(floating(v)*dt)*inverse) for v in data[6:8]]
        for i in range(math.ceil(count)-1):
            a, b = [single(math.sin(t)) for t in (x, y)]
            call(SIN, bits(a), bits(x))
            call(SIN, bits(b), bits(y))
            call(VECTOR, 0, bits(1+single(a*3.75)), bits(-2+single(b*-4)), bits(5))
            u, v = ((seed+i)%8)/8, ((seed+3*i+1)%16)/16
            p, q = (0, 85, 86, 0x3fffffff)[(seed+i)%4], 37*seed+11*i+9
            call(FLOAT, bits(u))
            call(FLOAT, bits(v))
            call(INT, p)
            call(INT, q)
            call(EMIT, 0, data[14], bits((300*u+100)*single(.1)), bits((700*v+300)*single(.1)),
                 0xe2, 0xb1, 0xc3, 170+p%86, (life+q%(spread+1)) & 0xffffffff, 0xffffffff)
            x, y = single(x+dx), single(y+dy)
            elapsed = single(elapsed-span)
            count = single(count-1)
        turn = single(2*math.pi)
        for t in (x, y):
            call(WRAP, bits(t % turn), bits(t), bits(turn), 0)
        data[4], data[5], data[8] = events[-2][1], events[-1][1], bits(elapsed)
    data[10] = bits(count)
    return data, events


def record(case, data, order):
    _, _, life, spread = inputs(case)
    block = bytearray([0xa5]*112)
    block[1], block[12], block[104] = 0xb1, 0xe2, 0xc3
    struct.pack_into(order+'15Ihh', block, 40, *data, life, spread)
    return block


class DirectionalGuest(CameraRibbonOracle):
    def __init__(self, words, case, phase, events):
        data, delta, _, _ = inputs(case)
        memory = dict.fromkeys(range(FRAME-32, STACK+40), 0x5a)
        memory.update(enumerate(record(case, data, '>'), RECORD))
        memory.update(enumerate(struct.pack('>I', delta), 0x800be9a4))
        memory.update(enumerate(struct.pack('>ff', .1, 2*math.pi), 0x800a1304))
        super().__init__(words, memory, phase=phase, entry=ENTRY, args=(RECORD,))
        self.frame = self.r[29]-232
        self.script = events
        self.events.clear()

    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            a, b = (self.r[word >> shift & 31] for shift in (21, 16))
            self.remainder = (a & 0xffffffff) % (b & 0xffffffff)
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.remainder
        else:
            super().execute(word)

    def record_call(self, target):
        assert self.r[29] == self.frame
        if target == SIN:
            args = self.f[12:13]
        elif target in (VECTOR, WRAP):
            args = [self.f[12], self.f[14], self.r[6]]
            if target == VECTOR:
                assert self.r[7] == self.frame+0xb4
                for i in range(3):
                    self.put(self.r[7]+4*i, bits(i+1), 4)
        elif target == EMIT:
            a, b, *args = self.arguments(11)
            assert (a, b) == (RECORD+84, self.frame+0xb4)
            assert [self.get(b+4*i, 4) for i in range(3)] == list(map(bits, [1, 2, 3]))
        else:
            assert target in (FLOAT, INT)
            args = []
        self.calls.append((target, *args))

    def hook(self, target):
        result = self.script[len(self.calls)-1][1]
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xbabe0000+i
        self.f[:20] = [0xbad00000]*20
        for i in range(4):
            self.put(self.frame+4*i, 0xabad0000+i, 4)
        if target in (SIN, WRAP, FLOAT):
            self.f[0] = result
        else:
            self.r[2] = result


class DirectionalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>172I', cls.rom, 0x114034))

    def test_paths(self):
        visited = set()
        for case in CASES:
            data, events = model(case)
            for phase in (0, 8):
                guest = DirectionalGuest(self.code, case, phase, events)
                want = guest.memory.copy()
                want.update(enumerate(record(case, data, '>'), RECORD))
                guest.run()
                self.assertEqual(guest.calls, [(e[0], *e[2:]) for e in events], case)
                self.assertEqual({a:v for a,v in guest.memory.items() if not guest.frame <= a < guest.frame+232},
                                 {a:v for a,v in want.items() if not guest.frame <= a < guest.frame+232}, case)
                visited.update(guest.visits)
        # The two break instructions guard division by zero.
        self.assertEqual({i for i in range(172) if ENTRY+4*i not in visited}, {113, 120})

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n:r[1] for _,n,r,_ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_150E6B84'], ENTRY)
        for addr, offset, size in ((ENTRY, 0x114034, 688), (0x8008a524, 0x22efe4, 4),
                                   (0x15149264, 0x176714, 180)):
            pos = elf_slot_offset(elf, addr, size)
            self.assertEqual(elf[pos:pos+size], self.rom[offset:offset+size])
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22efe4)[0], ENTRY)
        data, refs = payload(C/'build/src/game/generated_113D60.c.o', 'func_150E6B84')
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 16)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E6B84']
        self.assertEqual(len(rows), 7)

    def test_native(self):
        rows, script = [], []
        for case in CASES:
            data, delta, _, _ = inputs(case)
            after, events = model(case)
            rows.append((list(record(case, data, '<')), delta, list(record(case, after, '<')),
                         len(script), len(events)))
            script.extend([list(e)+[0]*(11-len(e)) for e in events])
        owner = (C/'src/game/generated_113D60.c').read_text()
        body = owner[owner.index('extern f32 D_800A1304,'):owner.index('/* Select one range,')]
        source = """#include <ultra64.h>
#include "structs.h"
f32 D_800BE9A4, D_800A1304 = 0.1f, D_800A1308 = 6.2831855f;
void func_151436B4(f32, f32, f32, vertex *);
f32 func_150ADA68(void);
"""+body+"""
static const struct Case {
    u8 before[112];
    u32 delta;
    u8 after[112];
    u32 first, count;
} cases[] = """+array(rows)+""";
static const u32 script[][11] = """+array(script)+""";
static union { u64 align; u8 bytes[112]; } record;
static u32 cursor, limit;
static int failed;
static vertex *direction;
static u32 bits(f32 x) { union {f32 f; u32 u;} v={x}; return v.u; }
static f32 number(u32 x) { union {u32 u; f32 f;} v={x}; return v.f; }
static u32 call(const u32 args[10]) {
    if (cursor>=limit) { failed=1; return 0; }
    const u32 *e=script[cursor++];
    if (e[0]!=args[0]) failed=2;
    for (int j=1;j<=9;j++) if (args[j]!=e[j+1]) failed=3;
    return e[1];
}
f32 sinf(f32 angle) {
    return number(call((u32[10]){0x15047d60,bits(angle)}));
}
f32 func_150ADA68(void) { return number(call((u32[10]){0x150ada68})); }
s32 func_150ADA20(void) { return call((u32[10]){0x150ada20}); }
void func_151436B4(f32 x, f32 y, f32 radius, vertex *out) {
    call((u32[10]){0x151436b4,bits(x),bits(y),bits(radius)});
    direction=out;
    *out=(vertex){1,2,3};
}
void *func_150E5FD0(struct17 *pos, struct17 *dir, f32 speed, f32 w, f32 h, u8 ch,
                    s32 ctx, u8 trace, u8 subtype, s16 life, s8 cb) {
    if ((u8 *)pos!=record.bytes+84 || (vertex *)dir!=direction ||
        direction->x!=1 || direction->y!=2 || direction->z!=3) failed=4;
    call((u32[10]){0x150e5fd0,bits(speed),bits(w),bits(h),ch,ctx,trace,subtype,life,cb});
    return NULL;
}
f32 func_15144528(f32 angle, f32 hi, f32 lo) {
    return number(call((u32[10]){0x15144528,bits(angle),bits(hi),bits(lo)}));
}
static int run(void) {
    if (sizeof(DirectionalEmitter113D60)!=68) return 5;
    for (const struct Case *c=cases;c<cases+sizeof(cases)/sizeof(*cases);c++) {
        for (int j=0;j<112;j++) record.bytes[j]=c->before[j];
        D_800BE9A4=number(c->delta);
        cursor=c->first;
        limit=cursor+c->count;
        func_150E6B84((struct260 *)record.bytes);
        if (failed) return failed;
        if (cursor!=limit) return 6;
        for (int j=0;j<112;j++) if (record.bytes[j]!=c->after[j]) return 7;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'emitter.c', Path(temp)/'emitter'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-fno-builtin', '-mstackrealign', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
