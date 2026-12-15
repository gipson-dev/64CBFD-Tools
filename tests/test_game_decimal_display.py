"""Check the seven-digit HUD renderer against US MIPS, the SDK macros and a decimal oracle."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_channel_dispatch import DispatchGuest, array
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY = 'func_151EADFC', 0x151EADFC
LOAD, RECT = 0x1510D0EC, 0x151E86E4
CURSOR, TABLE = 0x200000, 0x80090074
IDS = (2226, 2192, 2219, 2216, 2178, 2177, 2210, 2209, 2176, 2191)
VALUES = (-2147483648, -1, 0, 1, 9, 10, 99, 100, 408, 1000, 70000, 123456,
          1000000, 1002003, 5678901, 9999999, 10000000, 2147483647)
CASES = list(itertools.product(VALUES, (0, 1, 2, 0x40, 0x55, 0x7F),
                               ((236, 30), (186, 155), (-7, -4))))


def packet(texture):
    return [0xFD180000, texture, 0xF5180000, 0x07094250, 0xE6000000, 0,
            0xF3000000, 0x073FF000, 0xE7000000, 0, 0xF5181000, 0x94250, 0xF2000000, 0x7C07C]


def expected(value, missing, xy):
    digits = str(min(max(0, value), 9999999))
    x, y = [4*v for v in xy]
    events, data = [], []
    for index, digit in enumerate(digits):
        events.append((LOAD, IDS[int(digit)]))
        if not missing & (1 << index):
            start = x + 96*index
            data.extend(packet(0x80400000 + 4096*index))
            events.append((RECT, CURSOR+len(data)*4, start, y, start+128, y+128, 0, 0, 0, 1024, 1024))
            data.extend([0xA5A5A5A5]*6)
    return events, data


class DecimalGuest(DispatchGuest):
    def execute(self, w):
        rs, rt, rd = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31
        if not w >> 26 and w & 63 == 26:
            self.lo, self.hi = divmod(self.r[rs], self.r[rt])
        elif not w >> 26 and w & 63 == 16:
            self.r[rd] = self.hi
        elif not w >> 26 and w & 63 == 43:
            self.r[rd] = int(self.r[rs] < self.r[rt])
        else:
            super().execute(w)

    def dispatch(self, target, missing):
        assert self.r[29] == self.STACK-168
        if target == LOAD:
            assert self.r[5:8] == [0, 3, 0]
            self.events.append((LOAD, self.r[4]))
            result = 0x80000000 if missing & (1 << self.index) else 0x80400000 + 4096*self.index
            self.index += 1
        else:
            assert target == RECT
            args = self.r[4:8]+[self.get(self.r[29]+i, 4) for i in range(16, 40, 4)]
            self.events.append((RECT, *map(signed, args)))
            result = self.r[4]+24
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xCAFE0000+i
        self.r[2] = result

    def simulate(self, words, tables, value, missing, xy):
        self.memory.update(enumerate(tables, TABLE))
        self.memory.update(enumerate(bytes([165])*560, CURSOR))
        self.r[4:8] = [CURSOR, *(v & 0xFFFFFFFF for v in (*xy, value))]
        pc = self.index = 0
        for _ in range(1200):
            self.visits.add(pc)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 20, 21, 23):
                if op == 1:
                    assert rt == 1
                    take = signed(self.r[rs]) >= 0
                elif op == 23:
                    take = signed(self.r[rs]) > 0
                else:
                    take = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                if take or op < 20:
                    self.execute(words[pc+1])
                pc += 1+half(w) if take else 2
            elif op == 3 or w == 0x03E00008:
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(words[pc+1])
                if op != 3:
                    break
                self.dispatch(0x10000000 | ((w & 0x3FFFFFF) << 2), missing)
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('display function did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        for addr, size in self.writes:
            assert (self.STACK-168 <= addr <= self.STACK-size or CURSOR <= addr <= self.r[2]-size)
        return self.events, [self.get(p, 4) for p in range(CURSOR, self.r[2], 4)]


class DecimalDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.tables = cls.rom[0x234B34:0x234B78]
        cls.words = struct.unpack_from('>156I', cls.rom, 0x2182AC)
        src = (C/'src/game/generated_215960.c').read_text()
        start = src.index('Gfx *func_151EADFC(')
        cls.fragment = src[src.rindex('typedef struct {', 0, start):src.index('\n}', start)+2]

    def test_linked_display(self):
        self.assertEqual(struct.unpack('>17I', self.tables), IDS+tuple(10**k for k in range(7)))
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_215960.c.o', FN)
        self.assertEqual(len(refs), 6)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), self.words)
        for addr, n in ((ENTRY, 624), (LOAD, 648), (RECT, 700)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])

    def test_call_windows(self):
        for addr, delay, result in ((0x151EB808, 0xAFA8008C, 12), (0x151EB8B4, 0x250500AD, 8)):
            p = addr-0x15000000+0x2D4B0
            self.assertEqual(struct.unpack_from('>2I', self.rom, p), (0x0D47AB7F, delay))
            self.assertEqual(struct.unpack_from('>I', self.rom, p+result)[0], 0x00408025)

    def test_guest(self):
        for args in CASES:
            vm = DecimalGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.words, self.tables, *args), expected(*args), args)

    def test_native(self):
        fixtures = []
        for value, missing, xy in CASES:
            events, data = expected(value, missing, xy)
            ids = [e[1] for e in events if e[0] == LOAD]
            rects = [[(e[1]-CURSOR)//8, *e[2:]] for e in events if e[0] == RECT]
            fixtures.append((value, missing, *xy, len(ids), len(rects), len(data), ids,
                             rects or [[0]], data or [0]))
        source = """
#include <ultra64.h>
u32 func_1510D0EC(s32, s32 *, s32, s32);
Gfx *func_151E86E4(Gfx *, s32, s32, s32, s32, s32, s32, s32, s32, s32);
""" + self.fragment + """
s32 D_80090074[10] = DIGIT_IDS;
DecimalPlaces215960 D_8009009C = {{1, 10, 100, 1000, 10000, 100000, 1000000}};
static const struct {
    int value, missing, x, y, loads, rects, words, ids[7], args[7][10];
    u32 data[140];
} cases[] = FIXTURES;
static Gfx output[72];
static int k, loads, rects, error;
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    int i = loads++;
    if (i >= cases[k].loads || id != cases[k].ids[i] || extent || priority != 3 || retain)
        error = 1;
    return cases[k].missing & (1 << i) ? 0x80000000u : 0x80400000u + 4096*i;
}
Gfx *func_151E86E4(Gfx *p, s32 x, s32 y, s32 r, s32 b, s32 tile, s32 s, s32 t, s32 dx, s32 dy) {
    int args[] = {p-output-1, x, y, r, b, tile, s, t, dx, dy};
    for (int j=0; j<10; j++)
        if (rects >= cases[k].rects || cases[k].args[rects][j] != args[j]) error = 2;
    rects++;
    return p+3;
}
int run(void) {
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        loads = rects = error = 0;
        for (int i=0; i<72; i++) output[i].words.w0 = output[i].words.w1 = 0xA5A5A5A5;
        Gfx *result = func_151EADFC(output+1, cases[k].x, cases[k].y, cases[k].value);
        if (error || loads != cases[k].loads || rects != cases[k].rects) return 1;
        if (result != output+1+cases[k].words/2) return 2;
        for (int i=0; i<144; i++) {
            u32 expected = i>=2 && i<cases[k].words+2 ? cases[k].data[i-2] : 0xA5A5A5A5;
            if ((i%2 ? output[i/2].words.w1 : output[i/2].words.w0) != expected) return 3;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'digits.c', Path(temp)/'digits'
            src.write_text(source.replace('DIGIT_IDS', array(IDS)).replace('FIXTURES', array(fixtures))+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native digit case failed')
