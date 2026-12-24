"""Compare the multiplayer results panel against US MIPS and native SDK32."""
from typing import NamedTuple
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY, OUT = 'func_151EA15C', 0x151EA15C, 0x200000
LOAD, RECT, COLOR, PRINT = 0x1510D0EC, 0x151E86E4, 0x1504332C, 0x15042D94
TOTALS, PLAYERS = 0x151E9D18, 0x151E966C
RECORD, NAMES = 0x310000, 0x320000


class Case(NamedTuple):
    mode: int = 0
    paused: int = 0
    flags: int = 0
    slots: int = 15
    failure: int = 0
    compact: int = 0
    local: int = 0
    raised: int = 0
    status: int = 0
    alpha: int = 255
    y: int = 106


CASES = ([Case(m, p, f, y=133 if p else 106)
          for m in (0, 1, 8, 11, 12) for p in (0, 1) for f in (0, 1, 2, 0x6341)] +
         [Case(slots=mask, status=s, alpha=-7) for mask in range(16) for s in (0, 9, 10)] +
         [Case(mode=m, failure=f, flags=0x6341) for m in (0, 11) for f in (0x843, 0x887, 0x888)] +
         [Case(flags=f, paused=1, compact=c, local=l, raised=r, alpha=128, y=133)
          for f in (1, 0x40, 0x100, 0x200, 0x2000, 0x4000)
          for c in (0, 1) for l in (0, 1) for r in (0, 1)])


class PanelGuest(GridGuest):
    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 0 and w & 63 == 26:
            a, b = signed(self.r[rs]), signed(self.r[rt])
            assert b > 0
            self.lo = ((abs(a)//b) * (-1 if a < 0 else 1)) & 0xFFFFFFFF
        elif op == 32:
            value = self.get((self.r[rs]+half(w)) & 0xFFFFFFFF, 1)
            self.r[rt] = ((value ^ 128)-128) & 0xFFFFFFFF
        else:
            super().execute(w)

    def intercept(self, fn):
        args = self.r[4:8]
        sp = self.r[29]
        assert sp == self.STACK-344
        result = 0xDEADBEEF
        if fn in (RECT, TOTALS, PLAYERS):
            result = args[0]+16
            assert (args[0]-OUT) % 8 == 0
            args[0] = (args[0]-OUT)//8
            count = {RECT: 10, TOTALS: 3, PLAYERS: 5}[fn]
            args = args[:count]+[self.get(sp+i*4, 4) for i in range(4, count)]
        elif fn == PRINT:
            if args[3] != 0x800ABABC:
                args.append(self.get(sp+16, 4))
        elif fn == LOAD:
            result = 0x80000000 if args[0] == self.case.failure else 0x500000+args[0]
        else:
            assert fn == COLOR
        self.events.append((fn, *args))
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.r[2] = result

    def simulate(self, rom, c):
        self.case = c
        self.put(0x8008FDD4, RECORD, 4)
        self.put(0x800E0BD8, NAMES, 4)
        self.put(0x8008FDC0, c.flags, 2)
        for addr, value in ((RECORD+0x42, c.mode), (0x8008FD7C, c.status),
                            (0x800E0BD3, 2*c.compact), (0x8008FDC8, c.local),
                            (0x800E0B94, c.raised)):
            self.put(addr, value, 1)
        for i in range(4):
            player = 0x400000+0x400*i
            self.put(0x800CC5EC+i*812, player, 4)
            self.put(player+0x1AA, (2, 0, -1, 3)[i], 2)
            self.put(0x8008FE44+i, 4+i if c.slots & (1 << i) else -1, 1)
            self.put(0x80087270+i, (0, 9, c.status, 0)[i], 1)
            self.put(0x800E0C00+i, 3-i, 1)
            self.put(0x800E0AC0+i, i-1, 1)
            self.put(0x800E0AA0+i*2, i-9, 2)
            self.put(0x800E0AD0+i*2, 100+i, 2)
            self.put(RECORD+0x46+i*2, -20+i, 2)
            self.put(RECORD+0x66+i*12, (32767, -5, 1, 7)[i], 2)
            self.put(RECORD+0x6A+i*12, -15+i, 2)
            self.put(RECORD+0x6C+i*12, (1, 3, 0, -2)[i], 2)
            for j in range(3):
                self.put(0x800ABA90+i*4+j, i*40+j, 1)
        for i in range(100):
            self.put(NAMES+4*i, 0x600000+i, 4)
        self.memory.update(enumerate(bytes([165])*512, OUT))
        self.r[4:8] = [OUT, c.y, c.alpha & 0xFFFFFFFF, c.paused]
        self.writes.clear()
        pc = ENTRY
        for _ in range(8000):
            assert ENTRY <= pc < ENTRY+3232 and pc % 4 == 0
            w, delay = struct.unpack_from('>2I', rom, 0x21760C+pc-ENTRY)
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 6, 20, 21):
                take = (signed(self.r[rs]) <= 0 if op == 6 else
                        (self.r[rs] == self.r[rt]) == (op in (4, 20)))
                if op == 1:
                    assert rt in (0, 1)
                    take = (signed(self.r[rs]) >= 0) == (rt == 1)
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
            raise AssertionError('results panel did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert OUT <= self.r[2] <= OUT+512 and self.r[2] % 8 == 0
        for addr, width in self.writes:
            assert (self.STACK-344 <= addr <= self.STACK+16-width or OUT <= addr <= self.r[2]-width)
        return self.events, [self.get(p, 4) for p in range(OUT, self.r[2], 4)]


class PanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        src = (C/'src/game/generated_215960.c').read_text()
        start = src.index('Gfx *func_151EA15C(Gfx *commands,')
        cls.fragment = src[src.rindex('typedef struct {', 0, start):src.index('\n}', start)+2]

    def test_linked_results(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_215960.c.o', FN)
        self.assertEqual(len(refs), 106)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), struct.unpack_from('>808I', self.rom, 0x21760C))
        for addr, n in ((ENTRY, 3232), (0x151EB06C, 2244), (0x151EB930, 60), (0x151EC648, 2644)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])
        for site in (0x151EB90C, 0x151EB94C, 0x151ED058):
            self.assertEqual(struct.unpack_from('>I', elf, elf_slot_offset(elf, site, 4))[0],
                             0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))
        self.assertEqual([refs[k][0][1] for k in (436, 440, 448, 452)],
                         ['D_8008FE44'] * 4)
        # IDO addresses the second word relative to the start of the table.
        self.assertEqual(struct.unpack_from('>2H', raw, 448), (0x2610, 4))
        self.assertEqual(syms['D_8008FE44'] + 4, 0x8008FE48)

    def test_guest(self):
        for c in CASES:
            events, data = PanelGuest([0., 0., 0.]).simulate(self.rom, c)
            if c.mode in (11, 12) and c.paused:
                self.assertEqual((events, data), ([], []))
            if c == Case():
                values = [signed(e[-1]) for e in events if e[0] == PRINT and e[4] == 0x800ABAB0]
                self.assertEqual(values, [9999, -166, 0, 0])
            if c.mode == 8:
                self.assertEqual(sum(e[0] == PRINT and e[4] == 0x800ABAA8 for e in events), 3)

    def test_native(self):
        fixtures = []
        for case in CASES:
            events, data = PanelGuest([0., 0., 0.]).simulate(self.rom, case)
            fixtures.append((case, len(events), events or [(0,)], len(data), data or [0]))
        source = """
#include <ultra64.h>
s8 D_80087270[4], D_800E0C00[4], D_800E0BD3;
u8 D_800E0B94, D_800ABA90[4][4];
s16 D_800E0AA0[4];
u16 D_8008FDC0;
Gfx D_80090028;
static s16 record[80], players[4][214];
static u8 *names[100];
u8 **D_800E0BD8 = names;
s8 *D_8008FDD4 = (s8 *)record;
u32 func_1510D0EC(s32, s32 *, s32, s32);
void func_1504332C(u8, u8, u8, u8);
void func_15042D94(s32, s32, u8, u8 *, ...);
Gfx *func_151E86E4(Gfx *, s32, s32, s32, s32, s32, s32, s32, s32, s32);
Gfx *func_151E9D18(Gfx *, s32, s32);
Gfx *func_151E966C(Gfx *, s32, s32, s8, u8);
""" + self.fragment + """
PanelSlot151EA15C D_800CC5EC[4];
s8 D_8008FE44[4], D_8008FDC8, D_8008FD7C, D_800E0AC0[4];
s16 D_800E0AD0[4];
static const struct {
    struct {
        s32 mode, paused, flags, slots, failure, compact, local, raised, status, alpha, y;
    } input;
    int count;
    u32 events[64][11];
    int words;
    u32 data[128];
} cases[] = FIXTURES;
static Gfx out[66];
static int k, calls, error;
#define IN cases[k].input
#define CUR (p-out-1)
#define EVENT(...) do { u32 row[] = {__VA_ARGS__}; check(row, sizeof(row)/4); } while (0)
static void check(u32 *words, int n) {
    if (calls >= cases[k].count) { error = 1; return; }
    for (int i=0; i<n; i++) if (cases[k].events[calls][i] != words[i]) error = 2;
    calls++;
}
u32 func_1510D0EC(s32 id, s32 *size, s32 kind, s32 flags) {
    EVENT(0x1510D0EC, id, (u32)size, kind, flags);
    return id == IN.failure ? 0x80000000 : 0x500000+(u32)id;
}
void func_1504332C(u8 r, u8 g, u8 b, u8 a) {
    EVENT(0x1504332C, r, g, b, a);
}
void func_15042D94(s32 x, s32 y, u8 flags, u8 *fmt, ...) {
    __builtin_va_list args;
    __builtin_va_start(args, fmt);
    if (fmt == &D_800ABABC) {
        EVENT(0x15042D94, x, y, flags, (u32)fmt);
    } else {
        u32 v = fmt == &D_800ABAA8 ? (u32)__builtin_va_arg(args, u8 *) :
                                     (u32)__builtin_va_arg(args, int);
        EVENT(0x15042D94, x, y, flags, (u32)fmt, v);
    }
    __builtin_va_end(args);
}
Gfx *func_151E86E4(Gfx *p, s32 l, s32 t, s32 r, s32 b, s32 tile, s32 s, s32 v, s32 dx, s32 dy) {
    EVENT(0x151E86E4, CUR, l, t, r, b, tile, s, v, dx, dy);
    return p+2;
}
Gfx *func_151E9D18(Gfx *p, s32 x, s32 compact) {
    EVENT(0x151E9D18, CUR, x, compact);
    return p+2;
}
Gfx *func_151E966C(Gfx *p, s32 x, s32 n, s8 mode, u8 compact) {
    EVENT(0x151E966C, CUR, x, n, mode, compact);
    return p+2;
}
int run(void) {
    static const s16 live[] = {2, 0, -1, 3}, hits[] = {32767, -5, 1, 7}, stored[] = {1, 3, 0, -2};
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        error = calls = 0;
        D_8008FDC0 = IN.flags;
        D_8008FDD4[0x42] = IN.mode;
        D_8008FD7C = IN.status;
        D_800E0BD3 = IN.compact*2;
        D_8008FDC8 = IN.local;
        D_800E0B94 = IN.raised;
        for (int i=0; i<4; i++) {
            D_800CC5EC[i].player = (u8 *)players[i];
            players[i][0x1AA/2] = live[i];
            D_8008FE44[i] = IN.slots & (1<<i) ? 4+i : -1;
            D_80087270[i] = i==1 ? 9 : i==2 ? IN.status : 0;
            D_800E0C00[i] = 3-i;
            D_800E0AC0[i] = i-1;
            D_800E0AA0[i] = i-9;
            D_800E0AD0[i] = 100+i;
            record[0x46/2+i] = -20+i;
            record[0x66/2+6*i] = hits[i];
            record[0x6A/2+6*i] = -15+i;
            record[0x6C/2+6*i] = stored[i];
            for (int j=0; j<3; j++) D_800ABA90[i][j] = i*40+j;
        }
        for (int i=0; i<100; i++) names[i] = (u8 *)(0x600000+i);
        for (int i=0; i<66; i++) out[i].words.w0 = out[i].words.w1 = 0xA5A5A5A5;
        Gfx *result = func_151EA15C(out+1, IN.y, IN.alpha, IN.paused);
        if (error || calls != cases[k].count) return 1;
        if (result != out+1+cases[k].words/2) return 2;
        for (int i=0; i<132; i++) {
            u32 word = i>=2 && i<cases[k].words+2 ? cases[k].data[i-2] : 0xA5A5A5A5;
            if (word == 0x80090028) word = (u32)&D_80090028;
            if ((i%2 ? out[i/2].words.w1 : out[i/2].words.w0) != word) return 4;
        }
    }
    return 0;
}
"""
        ids = (0x843, 0x887, 0x888, 0x800ABAA8, 0x800ABAAC, 0x800ABAB0, 0x800ABAB8,
               0x800ABABC, 0x800ABAC0, 0x800ABAC4)
        bindings = [f'-Wl,--defsym,D_{x:X}=0x{x:X}' for x in ids]
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'panel.c', Path(temp)/'panel'
            src.write_text(source.replace('FIXTURES', array(fixtures))+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', '-fno-strict-aliasing', *bindings, str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native panel case failed')
