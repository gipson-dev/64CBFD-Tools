"""Compare slot-zero HUD and pause overlay against US MIPS and native SDK32."""
from typing import NamedTuple
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed, bits
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY, OUT = 'func_151EB06C', 0x151EB06C, 0x200000
GATE, HUD, RELEASE, DROP, LOAD = 0x151E564C, 0x151E89A0, 0x151EDB58, 0x1510D694, 0x1510D0EC
STAT, FLAG, FIND, GRID, NEW = 0x150859AC, 0x1509BE40, 0x1509B570, 0x151ED430, 0x151ED90C
VIEW, ORTHO, MODEL, NUMBER, ALT = 0x150900F0, 0x151EF954, 0x151EDBDC, 0x151EADFC, 0x151EA15C
ICON, OWNER, OTHER = 0x80090060, 0x80090058, 0x8009005C
DELAY, ALPHA, TIMER, LEVEL = 0x800900B8, 0x8008FDCC, 0x800E0C78, 0x800E0C30
FILL, ENV = 0xA5A5A5A5, 0xFB000000
LIST = [0xDE000000, 0x80090028]
IMAGES = (0x7D3, 0x7D4, 0x7FC, 0x7FD, 0x7F1, 0x7F2, 0x82F, 0x830, 0x80E, 0x80F)


class Case(NamedTuple):
    multi: int = 0
    paused: int = 1
    blocked: int = 0
    gate: int = 0
    state: int = 0
    hidden: int = 0
    mode: int = 4
    scene: int = 19
    delay: int = 5
    alpha: int = 224
    flags: int = 4
    sign: int = 0
    lives: int = 9
    value: int = 101
    checks: int = 0
    count: int = 3
    adjust: int = 0
    cost: int = -1
    cached: int = 0
    failure: int = 0


CASES = ([Case(multi=1, paused=0, blocked=i, gate=j, state=k, cached=1)
          for i in range(2) for j in range(2) for k in range(2)] +
         [Case(hidden=1, cached=i) for i in range(2)] +
         [Case(scene=s, mode=m, delay=d) for s in (0, 19) for m in (3, 4) for d in (-1, 0, 4)] +
         [Case(multi=m, alpha=a, delay=6) for m in range(2) for a in (-1, 0, 222, 223, 224, 32767)] +
         [Case(value=v, cached=i) for v in (-1, 0, 1, 10, 11, 99, 100, 101, 1000, 32000) for i in range(2)] +
         [Case(flags=0, sign=s, lives=v) for s in (-1, 0) for v in (0, 1, 2, 100, 101)] +
         [Case(checks=k, count=n) for k in range(4) for n in (-2, -1, 0, 1, 2, 3, 4)] +
         [Case(adjust=a, cost=v) for a in (0, 1, 2) for v in (-2, -1, 0, 7, 101, 102, 32000)] +
         [Case(failure=f, value=v) for f in range(4) for v in (0, 11)])


def expected(c, seed=-16):
    events, data = [], []
    owner, other = (1, 2) if c.cached else (0, 0)
    delay, alpha, icon, timer, level = c.delay, c.alpha, 99, 0, 88
    lives = c.flags & 4 or c.sign < 0

    def draw(fn, *args):
        events.append((fn, len(data)//2, *args))
        data.extend([FILL]*4)

    def result():
        return events, data, [owner, other, delay, alpha, icon, timer, level]

    if c.multi and not (c.paused or c.blocked):
        timer = 77
        events.append((GATE,))
        if not c.gate or c.state == 1:
            draw(HUD, 0, 255)
    if not c.paused or c.hidden:
        if owner:
            events.extend([(RELEASE, owner), (RELEASE, other)])
            owner = 0
        delay = alpha = 0
        return result()
    if c.mode == 4 and delay == 0:
        skip = {7, 8, 9, 19, 20, 21, *range(72, 78)} if c.scene == 19 else set()
        events.extend((DROP, 0x1640+i) for i in range(360) if i not in skip)
    if delay < 5:
        delay += 1
        return result()

    alpha = min(255, ((alpha+32+32768) & 65535)-32768)
    color = 0xFFFFFF00 | (alpha & 255)
    data.extend([*LIST, ENV, color])
    icon = 0x891
    events.extend((LOAD, i, 3, 0) for i in IMAGES[:10 if c.multi else 8])
    if c.multi:
        draw(GRID, icon, 148, 18, 3, 1, bits(1.), 0)
        draw(ALT, 133, alpha, 1)
        return result()

    events.extend([(STAT, 0, 6), (FLAG, 0, 0x5082, 26)])
    value = 1000000 if c.value == 32000 else c.value
    if c.checks & 1:
        events.append((FLAG, 0, 0x5083, 26))
        if not c.checks & 2:
            events.append((FIND, 0x83))
            if c.count < 3:
                value = 0 if c.count == -2 else int(value*c.count/3)
    if c.adjust == 1 and c.cost != -1:
        value = {0: 0, 32000: 1000000}.get(c.cost, value-c.cost)
    draw(GRID, icon, 148, 60, 3, 1, bits(1.), 0)
    if not owner:
        events.extend([(NEW, 164, 23, 0, bits(1.)), (NEW, 162, 8, 0, bits(1.))])
        owner, other = (0 if c.failure & 1 else 1), (0 if c.failure & 2 else 2)
    data.extend([0xD9FFFFFF, 0x220404, ENV, 0xFFFFFFFF])
    draw(VIEW, 1)
    events.append((ORTHO, *map(bits, [-160., 160., -120., 120., 1., 20000., 1.])))
    level = alpha
    offset = seed
    if owner and value > 0:
        offset = -16*max(1, len(str(value-1)))
        draw(MODEL, owner, bits(offset-10.), bits(-83.), 0x3E8A3D70)
    if other and lives:
        draw(MODEL, other, bits(70.), bits(80.), bits(.3))
    data.extend([*LIST, 0xEF002C3F, 0x504244])
    if lives:
        events.append((STAT, 0, 3))
        data.extend([ENV, color])
        draw(NUMBER, 236, 30, min(99, c.lives-1) if c.lives else 0)
    if value > 0:
        data.extend([0xE7000000, 0, ENV, color])
        icon = 0x7F6
        draw(GRID, icon, offset+165, 170, 1, 1, bits(1.), 0)
        draw(NUMBER, offset+173, 155, value)
    return result()


class PauseGuest(GridGuest):
    def execute(self, w):
        if w >> 26 == 32:
            value = self.get((self.r[w >> 21 & 31]+half(w)) & 0xFFFFFFFF, 1)
            self.r[w >> 16 & 31] = ((value ^ 128)-128) & 0xFFFFFFFF
        else:
            super().execute(w)

    def intercept(self, fn):
        a, b, d, e = self.r[4:8]
        sp = self.r[29]
        assert sp == self.STACK-152
        c = self.case
        result = 0xDEADBEEF
        if fn in (HUD, GRID, VIEW, MODEL, NUMBER, ALT):
            assert (a-OUT) % 8 == 0
            result = a+16
            args = [(a-OUT)//8]
            if fn == GRID:
                assert b == ICON
                args += [self.get(ICON, 4), d, e]+[self.get(sp+i, 4) for i in range(16, 32, 4)]
            elif fn == MODEL:
                args += [b, d, e, self.get(sp+16, 4)]
            elif fn == HUD:
                args += [b, d]
            elif fn == VIEW:
                args += [b]
            else:
                args += [b, signed(d), signed(e)]
        elif fn == ORTHO:
            assert a == 0x800E0C38
            args = [b, d, e]+[self.get(sp+i, 4) for i in range(16, 32, 4)]
        elif fn == GATE:
            args, result = [], c.gate
        elif fn == LOAD:
            assert b == sp+112
            self.put(b, 4096, 4)
            args = [a, d, e]
        elif fn in (DROP, RELEASE):
            args = [a]
        elif fn == STAT:
            args, result = [a, b], c.value if b == 6 else c.lives
        elif fn == NEW:
            args = [a, b, d, e]
            result = 0 if c.failure & (1 if a == 164 else 2) else (1 if a == 164 else 2)
        elif fn == FLAG:
            args, result = [a, b, d], c.checks & (1 if b == 0x5082 else 2)
        else:
            assert fn == FIND
            args, result = [a], 0 if c.count == -2 else 0x400000
        self.events.append((fn, *args))
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.f[:20] = [bits(-99.)]*20
        self.r[2] = result & 0xFFFFFFFF

    def simulate(self, rom, case, seed=-16):
        c = self.case = case
        for address, value in ((0x800D2E4C, 0x300000), (0x8008FDD4, 0x310000),
                               (0x800B0DF0, 0x320000), (0x800891C4, 0x330000),
                               (0x330008, 0x1640), (0x800BE9F0, c.scene), (0x400064, c.count),
                               (0x800BE628, 0x340000), (0x340004, bits(320.)), (0x340008, bits(240.)),
                               (ICON, 99), (OWNER, c.cached), (OTHER, 2*c.cached),
                               (self.STACK-12, seed)):
            self.put(address, value, 4)
        for address, value in ((0x300019, c.flags), (0x310042, c.state), (0x320008, c.mode),
                               (0x320009, 2), (0x8008FDA8, c.sign), (0x800BE616, c.multi),
                               (0x800BEAC0, c.paused), (0x800BEAC1, c.blocked),
                               (0x8008FEF0, c.hidden), (0x800C35EA, c.adjust), (DELAY, c.delay)):
            self.put(address, value, 1)
        for address, value in ((0x800C3C9E, c.cost), (ALPHA, c.alpha), (TIMER, 77), (LEVEL, 88)):
            self.put(address, value, 2)
        self.memory.update(enumerate(rom[0x25059C:0x2505A8], 0x800ABADC))
        self.memory.update(enumerate(bytes([165])*256, OUT))
        self.r[4] = OUT
        self.writes.clear()
        pc = ENTRY
        for _ in range(8000):
            assert ENTRY <= pc < ENTRY+2244 and pc % 4 == 0
            w, delay = struct.unpack_from('>2I', rom, 0x21851C+pc-ENTRY)
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 6, 20, 21):
                take = (signed(self.r[rs]) <= 0 if op == 6 else
                        (self.r[rs] == self.r[rt]) == (op in (4, 20)))
                if take or op < 20:
                    self.execute(delay)
                pc += 4+4*half(w) if take else 8
            elif w == 0x03E00008:
                self.execute(delay)
                break
            elif op == 3:
                self.r[31] = pc+8
                self.execute(delay)
                self.intercept(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 8
            else:
                self.execute(w)
                pc += 4
        else:
            raise AssertionError('pause callback did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert OUT <= self.r[2] <= OUT+256 and self.r[2] % 8 == 0
        for addr, width in self.writes:
            assert (self.STACK-152 <= addr <= self.STACK-width or OUT <= addr <= self.r[2]-width or
                    (addr, width) in ((OWNER, 4), (OTHER, 4), (DELAY, 1), (ALPHA, 2),
                                      (ICON, 4), (TIMER, 2), (LEVEL, 2)))
        state = [self.get(OWNER, 4), self.get(OTHER, 4), (self.get(DELAY, 1)^128)-128,
                 (self.get(ALPHA, 2)^32768)-32768, self.get(ICON, 4), self.get(TIMER, 2),
                 (self.get(LEVEL, 2)^32768)-32768]
        return self.events, [self.get(p, 4) for p in range(OUT, self.r[2], 4)], state


class PauseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        src = (C/'src/game/generated_215960.c').read_text()
        start = src.index('Gfx *func_151EB06C(Gfx *commands)')
        cls.fragment = src[src.rindex('typedef struct {', 0, start):src.index('\n}', start)+2]

    def test_linked_pause(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_215960.c.o', FN)
        self.assertEqual(len(refs), 165)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), struct.unpack_from('>561I', self.rom, 0x21851C))
        for addr, n in ((ENTRY, 2244), (0x151E8620, 196)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x234A80)[0], ENTRY)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x215B04)[0], 0x00A0F809)

    def test_guest(self):
        for case in CASES:
            vm = PauseGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.rom, case), expected(case), case)

    def test_missing_model_stack_word(self):
        # Retail uses the incoming stack contents only when the count is visible
        # and the first model is absent. Native C chooses the -16 case.
        for failure in range(4):
            for seed in (-48, 0, 24):
                case = Case(failure=failure, value=101)
                vm = PauseGuest([0., 0., 0.])
                self.assertEqual(vm.simulate(self.rom, case, seed), expected(case, seed))
                self.assertEqual(expected(case, seed) == expected(case), not (failure & 1))

    def test_native(self):
        fixtures = []
        for case in CASES:
            events, data, state = expected(case)
            fixtures.append((case, len(events), events or [(0,)], len(data), data or [0], state))
        source = """
#include <ultra64.h>
#include "structs.h"
typedef struct { u32 id; } ResourceOwner215960;
static struct102 actor;
static struct104 scene;
static s8 record[0x43];
static s32 resources[3] = {0, 0, 0x1640};
static f32 viewport[] = {0, 320, 240};
static struct { u32 pad[25]; s32 count; } object;
struct102 *D_800D2E4C = &actor;
struct104 *D_800B0DF0 = &scene;
s32 *D_800891BC[3] = {0, 0, resources};
s8 *D_8008FDD4 = record, D_8008FDA8, D_8008FEF0, D_800900B8;
u8 D_800BE616, D_800BEAC0, D_800BEAC1, D_800C35EA;
s16 D_8008FDCC, D_800E0C78, D_800C3C9E, D_800E0C30;
s32 D_800BE9F0, D_800BE628;
Gfx D_80090028;
Mtx D_800E0C38;
ResourceOwner215960 *D_80090058, *D_8009005C;
f32 D_800ABADC = 20000.f, D_800ABAE0 = 0.2699999809f, D_800ABAE4 = .3f;
Gfx *func_151E89A0(Gfx *, s32, s32);
u32 func_1510D0EC(s32, s32 *, s32, s32);
s32 func_150859AC(s16, s16);
Gfx *func_151EADFC(Gfx *, s32, s32, s32);
s32 func_151EA15C(Gfx *, s32, s32, s32);
""" + self.fragment + """
HudPanelImage151EC3E8 D_80090060;
static const struct {
    struct {
        s32 multi, paused, blocked, gate, state, hidden, mode, scene, delay, alpha;
        s32 flags, sign, lives, value, checks, count, adjust, cost, cached, failure;
    } input;
    int count;
    u32 events[360][9];
    int words;
    u32 data[64], state[7];
} cases[] = FIXTURES;
static Gfx out[34];
static ResourceOwner215960 models[2] = {{1}, {2}};
static int k, calls, error;
#define IN cases[k].input
#define CUR (p-out-1)
#define EVENT(...) do { u32 row[] = {__VA_ARGS__}; check(row, sizeof(row)/4); } while (0)
static void check(u32 *words, int n) {
    if (calls >= cases[k].count) { error = 1; return; }
    for (int i=0; i<n; i++) if (cases[k].events[calls][i] != words[i]) error = 2;
    calls++;
}
static u32 raw(f32 f) { union { f32 f; u32 u; } v = {f}; return v.u; }
static u32 id(ResourceOwner215960 *m) { return m ? m->id : 0; }
s32 func_151E564C(void) { EVENT(0x151E564C); return IN.gate; }
Gfx *func_151E89A0(Gfx *p, s32 x, s32 y) { EVENT(0x151E89A0, CUR, x, y); return p+2; }
void func_151EDB58(ResourceOwner215960 *m) { EVENT(0x151EDB58, id(m)); }
void func_1510D694(s32 i) { EVENT(0x1510D694, i); }
u32 func_1510D0EC(s32 i, s32 *size, s32 a, s32 b) {
    EVENT(0x1510D0EC, i, a, b);
    *size = 4096;
    return 0x80000000;
}
s32 func_150859AC(s16 slot, s16 field) {
    EVENT(0x150859AC, slot, field);
    return field == 6 ? IN.value : IN.lives;
}
s32 func_1509BE40(s32 n, ...) {
    __builtin_va_list args;
    __builtin_va_start(args, n);
    s32 selector = __builtin_va_arg(args, s32);
    s32 key = __builtin_va_arg(args, s32);
    __builtin_va_end(args);
    EVENT(0x1509BE40, n, selector, key);
    return IN.checks & (selector == 0x5082 ? 1 : 2);
}
u16 *func_1509B570(s32 n) {
    EVENT(0x1509B570, n);
    return IN.count == -2 ? NULL : (u16 *)&object;
}
Gfx *func_151ED430(Gfx *p, u8 *image, s32 x, s32 y, s32 w, s32 h, f32 scale, s32 flags) {
    if (image != (u8 *)&D_80090060) error = 3;
    EVENT(0x151ED430, CUR, D_80090060.resource, x, y, w, h, raw(scale), flags);
    return p+2;
}
ResourceOwner215960 *func_151ED90C(s32 kind, s32 selector, s32 mode, f32 scale) {
    EVENT(0x151ED90C, kind, selector, mode, raw(scale));
    int index = kind == 164 ? 0 : 1;
    return (IN.failure & (1 << index)) ? NULL : models+index;
}
s32 func_150900F0(Gfx *p, s32 mode) { EVENT(0x150900F0, CUR, mode); return (s32)(p+2); }
void func_151EF954(Mtx *m, f32 l, f32 r, f32 b, f32 t, f32 n, f32 f, f32 scale) {
    if (m != &D_800E0C38) error = 4;
    EVENT(0x151EF954, raw(l), raw(r), raw(b), raw(t), raw(n), raw(f), raw(scale));
}
Gfx *func_151EDBDC(Gfx *p, ResourceOwner215960 *m, f32 x, f32 y, f32 scale) {
    EVENT(0x151EDBDC, CUR, id(m), raw(x), raw(y), raw(scale));
    return p+2;
}
Gfx *func_151EADFC(Gfx *p, s32 x, s32 y, s32 n) {
    EVENT(0x151EADFC, CUR, x, y, n);
    return p+2;
}
s32 func_151EA15C(Gfx *p, s32 x, s32 y, s32 mode) {
    EVENT(0x151EA15C, CUR, x, y, mode);
    return (s32)(p+2);
}
int run(void) {
    D_800BE628 = (s32)viewport;
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        error = calls = 0;
        actor.unk19 = IN.flags;
        scene.unk8 = IN.mode;
        scene.unk9 = 2;
        record[0x42] = IN.state;
        object.count = IN.count;
        D_800BE616 = IN.multi;
        D_800BEAC0 = IN.paused;
        D_800BEAC1 = IN.blocked;
        D_8008FEF0 = IN.hidden;
        D_800BE9F0 = IN.scene;
        D_800900B8 = IN.delay;
        D_8008FDCC = IN.alpha;
        D_8008FDA8 = IN.sign;
        D_800C35EA = IN.adjust;
        D_800C3C9E = IN.cost;
        D_80090058 = IN.cached ? models : NULL;
        D_8009005C = IN.cached ? models+1 : NULL;
        D_80090060.resource = 99;
        D_800E0C78 = 77;
        D_800E0C30 = 88;
        for (int i=0; i<34; i++) out[i].words.w0 = out[i].words.w1 = 0xA5A5A5A5;
        Gfx *result = func_151EB06C(out+1);
        if (error || calls != cases[k].count) return 1;
        if (result != out+1+cases[k].words/2) return 2;
        u32 state[] = {id(D_80090058), id(D_8009005C), D_800900B8, D_8008FDCC,
                       D_80090060.resource, D_800E0C78, D_800E0C30};
        for (int i=0; i<7; i++) if (state[i] != cases[k].state[i]) return 3;
        for (int i=0; i<68; i++) {
            u32 word = i>=2 && i<cases[k].words+2 ? cases[k].data[i-2] : 0xA5A5A5A5;
            if (word == 0x80090028) word = (u32)&D_80090028;
            if ((i%2 ? out[i/2].words.w1 : out[i/2].words.w0) != word) return 4;
        }
    }
    return 0;
}
"""
        # IDO uses the three labels and stack pad for scheduling and layout.
        # Bind the original absolute resource symbols in the native fixture.
        ids = (0x1647, 0x1648, 0x1653, 0x1654, *IMAGES, 0x891, 0x7F6)
        bindings = [f'-Wl,--defsym,D_{x:X}=0x{x:X}' for x in ids if x not in (0x7FD, 0x80F)]
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'pause.c', Path(temp)/'pause'
            src.write_text(source.replace('FIXTURES', array(fixtures))+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', '-Wno-unused-label',
                                   '-Wno-unused-variable', *bindings, str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native pause case failed')
