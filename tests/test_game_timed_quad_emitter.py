"""Exercise the timed camera-relative quad emitter and its 28-argument factory call."""
import math
import csv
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
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, CONST, VIEW = 0x150E5AE0, 0x800A1170, 0x220000
STATE, DELTA, ORIGIN = 0x80088A04, 0x800BE9E4, 0x800DBFF0
PARAMS, TIMER, AMOUNT = 0x800D9A04, 0x800D9A10, 0x800D9A14
RNG, GROUND, SIN, COS, QUAD = 0x151EF610, 0x150E4514, 0x15047D60, 0x15047C00, 0x150E1AB0
FRAME = STACK - 208


def f32(v):
    return floating(bits(v))


def draws(case):
    # Use a fixed stream to compare call order, opposite flips and angle separations.
    seed = case[-1]
    return [seed, seed >> 1, 7, 4 + seed % 7, 199, 0, seed & 1,
            0x3fffffff, 3, 200, 201, 1, 8, 8, 120, 195, 0] * 3


CASES = [(state, timer, step, amount, cap, width, seed)
         for state, timer, step, amount, cap, width in (
             (0, 40, 1, 5, 10, 0), (2, 128, 4, 9, 10, 20),
             (1, 29, 1, 1, 10, 1), (1, 28, 2, 3, 10, 20),
             (1, 30, 1, 7, 8, 20), (1, 29, 2, 6, 7, 360),
             (1, 128, 2, 19, 19, 20), (1, 130, 1, 11, 30, 20),
             (1, 131, 2, 1, 30, 20), (1, -17, 3, 28, 30, 8),
             (1, 55, 0, 0, 0, 1), (1, 80, 2, 31, 40, 180))
         for seed in range(22)]


def model(case):
    state, timer, step, amount, cap, width, seed = case
    events = []
    stream = iter(draws(case))

    def draw():
        events.append((RNG,))
        return next(stream)

    if state == 1:
        timer += step
        if timer >= 131:
            timer = -(draw() % 30)
        if timer <= 30:
            amount = max(0, amount - step)
            state = int(amount > 0)
        elif amount < cap:
            amount += 2 * step
        events.append((GROUND, amount))
        for chance in range(amount + 1, 0, -10):
            if chance < 10 and draw() % 11 != chance:
                continue
            angles = [seed - 11 - width + 2 * (draw() % width) for _ in range(2)]
            end_y = draw() % 200
            begin_y = end_y + draw() % 200 - 100
            rise = 150 if abs(angles[0] - angles[1]) < 5 else 0
            angles[1 - draw() % 2] += 180
            coords = []
            for a, h in zip(angles, (begin_y, end_y)):
                rad = f32(a * f32(math.pi / 180))
                events.extend([(SIN, bits(rad)), (COS, bits(rad))])
                coords.extend([f32(f32(math.sin(rad)) * 3000) + 17.25, h + rise - 8.5,
                               f32(f32(math.cos(rad)) * 3000) + 4.75])
            events.append((QUAD, 0, *map(bits, coords + [160, 10, 4, 360]),
                           15, 67, 0, 0, 0, 0, 0, 0, 0xffffffff, *([0] * 8)))
    return (state, timer, amount), events


class Emitter(CameraRibbonOracle):
    def __init__(self, code, table, case):
        state, timer, step, amount, cap, width, seed = case
        memory = dict.fromkeys(range(FRAME-32, STACK+32), 0x5a)
        memory.update(enumerate(table, CONST))
        for address, value in ((STATE, state), (DELTA, step), (TIMER, timer), (AMOUNT, amount),
                               (PARAMS, seed-11), (PARAMS+4, width), (PARAMS+8, cap), (ORIGIN, VIEW)):
            put(memory, address, value & 0xffffffff)
        for i, value in enumerate([17.25, -8.5, 4.75]):
            put(memory, VIEW + 0x2f8 + 4*i, bits(value))
        super().__init__(code, memory, entry=ENTRY, args=(0xdeadbeef, 12, 23, 34))
        self.stream = iter(draws(case))
        self.events.clear()

    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 26:
            x, y = (self.r[word >> shift & 31] for shift in (21, 16))
            assert x < 2**31 and 0 < y < 2**31
            self.quotient, self.remainder = divmod(x, y)
        elif word >> 26 == 0 and word & 63 in (16, 18):
            self.r[word >> 11 & 31] = self.remainder if word & 63 == 16 else self.quotient
        else:
            super().execute(word)

    def record_call(self, target):
        assert self.r[29] == FRAME
        if target in (SIN, COS):
            args = [self.f[12]]
        else:
            args = self.arguments({RNG: 0, GROUND: 1, QUAD: 28}[target])
        self.calls.append((target, *args))

    def hook(self, target):
        angle = self.f[12]
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000 + r
        self.f[:20] = [0xbad00000]*20
        for j in range(4):
            self.put(FRAME+4*j, 0xbad00000+j, 4)
        if target == RNG:
            self.r[2] = next(self.stream)
        elif target in (SIN, COS):
            self.f[0] = bits((math.sin if target == SIN else math.cos)(floating(angle)))


class EmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>313I', rom, 0x112f90))
        cls.table = rom[0x245c30:0x245c48]
        assert cls.table == struct.pack('>6f', *([math.pi / 180, 3000, 3000] * 2))

    def test_paths(self):
        visited = set()
        for case in CASES:
            guest = Emitter(self.code, self.table, case)
            expected, calls = model(case)
            before = guest.memory.copy()
            for address, value in zip((STATE, TIMER, AMOUNT), expected):
                put(before, address, value & 0xffffffff)
            guest.run()
            self.assertEqual(guest.calls, calls, case)
            self.assertEqual({a:b for a,b in before.items() if not FRAME <= a < STACK},
                             {a:b for a,b in guest.memory.items() if not FRAME <= a < STACK}, case)
            visited.update(guest.visits)
        missing = {i for i in range(313) if ENTRY + i*4 not in visited}
        # Positive divisors and the nonnegative 30-bit RNG bypass compiler traps.
        self.assertLessEqual(missing, {102, 106, 107, 108, 120, 124, 125, 126, 135, 139, 140,
                                       141, 153, 157, 158, 159, 187, 188, 189})

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        start = elf_slot_offset(elf, ENTRY, 1264)
        self.assertEqual(list(struct.unpack_from('>316I', elf, start)), self.code + [0]*3)
        start = elf_slot_offset(elf, CONST, 24)
        self.assertEqual(elf[start:start+24], self.table)
        data, refs = payload(C/'build/src/game/generated_112F90.c.o', 'func_150E5AE0')
        self.assertEqual(len(refs), 43)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E5AE0']
        self.assertEqual([int(r['offset'], 16) for r in rows], [596, 672, 692])
        caller, refs = payload(C/'build/src/game/generated_117490.c.o', 'func_150EA8E0')
        self.assertEqual(refs[12][0][1], 'func_150E5AE0')
        self.assertEqual(len(caller), 36)

    def test_native(self):
        source = (C/'src/game/generated_112F90.c').read_text()
        source += """
const f32 D_800A1170=0.01745329238474369f, D_800A1174=3000, D_800A1178=3000;
const f32 D_800A117C=0.01745329238474369f, D_800A1180=3000, D_800A1184=3000;
static View112F90 view;
View112F90 *D_800DBFF0=&view;
s32 D_80088A04, D_800BE9E4, D_800D9A04, D_800D9A08, D_800D9A0C, D_800D9A10, D_800D9A14;
static const u32 trace[] = {
"""
        fixtures, trace = [], []
        for case in CASES:
            result, calls = model(case)
            fixtures.append((*case, *result, len(trace)))
            stream = iter(draws(case))
            for call in calls:
                trace.extend(call)
                if call[0] == RNG:
                    trace.append(next(stream))
                if call[0] in (SIN, COS):
                    trig = math.sin if call[0] == SIN else math.cos
                    trace.append(bits(trig(floating(call[1]))))
        source += ',\n'.join(','.join(map(hex, trace[i:i+12])) for i in range(0, len(trace), 12))
        source += '\n};\nstatic const int cases[][11] = {\n'
        source += ',\n'.join('{'+','.join(map(str, row))+'}' for row in fixtures)
        source += """
};
static unsigned pos;
static u32 word(f32 v) { u32 x; __builtin_memcpy(&x,&v,4); return x; }
static u32 next(void) {
    if (pos>=sizeof(trace)/sizeof(trace[0])) __builtin_trap();
    return trace[pos++];
}
static void expect(u32 v) { if (next()!=v) __builtin_trap(); }
s32 func_151EF610(void) { expect(0x151ef610); return next(); }
void func_150E4514(s32 v) { expect(0x150e4514); expect(v); }
static f32 trig(u32 tag, f32 angle) {
    expect(tag); expect(word(angle));
    u32 x=next(); f32 v; __builtin_memcpy(&v,&x,4); return v;
}
f32 sinf(f32 a) { return trig(0x15047d60,a); }
f32 cosf(f32 a) { return trig(0x15047c00,a); }
void func_150E1AB0(s32 n, f32 x, f32 y, f32 z, f32 tx, f32 ty, f32 tz,
    f32 p, f32 q, f32 r, f32 s, s16 life, u16 texture, s8 mode, s16 a, s16 b,
    void *obj, u8 c, u8 d, s32 e, u8 f, u8 g, f32 h, f32 i, f32 j, f32 k, f32 l, f32 m) {
    const u32 values[] = {n,word(x),word(y),word(z),word(tx),word(ty),word(tz),
        word(p),word(q),word(r),word(s),life,texture,mode,a,b,(u32)obj,c,d,e,f,g,
        word(h),word(i),word(j),word(k),word(l),word(m)};
    expect(0x150e1ab0);
    for (int t=0;t<28;t++) expect(values[t]);
}
static int run(void) {
    view.x=17.25f; view.y=-8.5f; view.z=4.75f;
    for (unsigned i=0;i<sizeof(cases)/sizeof(cases[0]);i++) {
        const int *v=cases[i];
        if (pos!=(unsigned)v[10]) return 1;
        D_80088A04=v[0]; D_800D9A10=v[1]; D_800BE9E4=v[2]; D_800D9A14=v[3];
        D_800D9A0C=v[4]; D_800D9A08=v[5]; D_800D9A04=v[6]-11;
        func_150E5AE0();
        if (D_80088A04!=v[7] || D_800D9A10!=v[8] || D_800D9A14!=v[9]) return 2;
        if (D_800BE9E4!=v[2] || D_800D9A0C!=v[4] || D_800D9A08!=v[5] || D_800D9A04!=v[6]-11) return 3;
    }
    return pos!=sizeof(trace)/sizeof(trace[0]);
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'emit.c', Path(temp)/'emit'
            src.write_text(source + START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-fno-builtin', '-mstackrealign', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
