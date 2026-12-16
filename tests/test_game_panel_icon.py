"""Check panel commands, rectangle calls and icon caching against US MIPS and SDK32."""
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
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_decimal_display import DecimalGuest
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY = 'func_151EEBE8', 0x151EEBE8
LOAD, RECT, FETCH, FREE, DRAW = 0x1510D0EC, 0x151E86E4, 0x1502B7F0, 0x10004074, 0x151ED430
ALPHA, KEY, IMAGE = 0x800E0A94, 0x800E0C85, 0x8009013C
CURSOR, TABLE = 0x200000, 0x210000
SYNC, FILL = 0xE7000000, 0xA5A5A5A5
ICONS = (0xFE01, 0, 0x2345, 0xFFFF)
# Input icon, cached key, old descriptor and byte size of resource 29.
SCENARIOS = ((0, 1, 0, 8), (1, 2, 0xDEADBEEF, 0), (0, 0, 0, 8),
             (1, 5, 33, 8), (2, 1, 0, 5), (2, 1, 9, 6), (3, 1, 0, 8),
             (4, 1, 42, 8), (0, 9, 25, 0), (255, 0, 12, 8),
             (256, 1, 88, 8), (-1, 0, 55, 8), (-2, 2, 99, 8),
             (2147483647, 0, 1, 8), (-2147483648, 1, 4, 8))
CASES = [(*case, mask, alpha) for case, mask, alpha in
         itertools.product(SCENARIOS, range(4), (0, 1, 128, 255))]


def expected(icon, key, image, size, missing, alpha):
    events, data = [], [SYNC, 0, 0xFB000000, 0xFFFFFF00 | alpha]

    def rectangle(left, top, right, bottom, s, t, dx):
        events.append((RECT, len(data)//2, left, top, right, bottom, 0, s, t, dx, 1024))
        data.extend([FILL]*6)

    events.append((LOAD, 0x7FB))
    if not missing & 1:
        data.extend([0xFD100000, 0x80400000, 0xF5100000, 0x7054260, 0xE6000000, 0,
                     0xF3000000, 0x75FF000, SYNC, 0, 0xF5101800, 0x54260,
                     0xF2000000, 0xBC07C, 0xEF002C3F, 0x504244])
        rectangle(400, 256, 592, 512, 0, 0, 1024)
        rectangle(592, 256, 784, 512, 47*32, 0, -1024)
    data.extend([SYNC, 0])
    events.append((LOAD, 0x887))
    if not missing & 2:
        data.extend([0xFD180000, 0x80401000, 0xF5180000, 0x7094250, 0xE6000000, 0,
                     0xF3000000, 0x73FF000, SYNC, 0, 0xF5181000, 0x94250,
                     0xF2000000, 0x7C07C])
        rectangle(592, 188, 656, 252, 0, 0, 1024)
        rectangle(384, 188, 464, 252, 512, 512, 1024)
    wanted = (icon+1) & 0xFFFFFFFF
    if key != wanted:
        events.append((FETCH, 29))
        image = ICONS[icon] if 0 <= icon < size//2 else 0
        events.append((FREE, bool(size), key, image))
        key = wanted & 255
    if image:
        data.extend([SYNC, 0])
        events.append((DRAW, len(data)//2, image, 148, 96, 1, 2, 0x3F800000, 0))
        data.extend([FILL]*4)
    return events, data, key, image


class PanelGuest(DecimalGuest):
    def execute(self, w):
        if w >> 26 == 17 and w >> 21 & 31 == 4:  # mtc1
            assert w >> 11 & 31 == 4
            self.scale = self.r[w >> 16 & 31]
        elif w >> 26 == 57:  # swc1
            assert w >> 16 & 31 == 4
            self.put(self.r[w >> 21 & 31]+half(w), self.scale, 4)
        elif w >> 26 == 37:  # lhu
            addr = (self.r[w >> 21 & 31]+half(w)) & 0xFFFFFFFF
            self.r[w >> 16 & 31] = self.get(addr, 2)
        else:
            super().execute(w)

    def dispatch(self, target):
        sp = self.r[29]
        assert sp == self.STACK-152
        a, b, c, d = self.r[4:8]
        if target == LOAD:
            assert (b, c, d) == (0, 3, 0)
            self.events.append((LOAD, a))
            result = 0x80000000 if self.missing & (1 << self.index) else 0x80400000+4096*self.index
            self.index += 1
        elif target == RECT:
            args = [b, c, d]+[self.get(sp+i, 4) for i in range(16, 40, 4)]
            self.events.append((RECT, (a-CURSOR)//8, *map(signed, args)))
            result = a+24
        elif target == FETCH:
            assert a == sp+72 and self.get(a, 4) == 0 and b == 1
            self.events.append((FETCH, c))
            self.put(a, TABLE if self.size else 0, 4)
            result = self.size
        elif target == FREE:
            assert a == (TABLE if self.size else 0)
            self.events.append((FREE, bool(a), self.get(KEY, 1), self.get(IMAGE, 4)))
            result = 0
        else:
            assert target == DRAW and b == IMAGE
            args = [self.get(sp+i, 4) for i in range(16, 32, 4)]
            self.events.append((DRAW, (a-CURSOR)//8, self.get(b, 4), c, d, *args))
            result = a+16
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xCAFE0000+i
        self.r[2] = result

    def simulate(self, words, icon, key, image, size, missing, alpha):
        self.size, self.missing = size, missing
        self.memory.update(enumerate(struct.pack('>4H', *ICONS)[:size], TABLE))
        self.memory.update(enumerate(bytes([165])*320, CURSOR))
        self.put(ALPHA, alpha, 1)
        self.put(KEY, key, 1)
        self.put(IMAGE, image, 4)
        self.writes.clear()
        self.r[4:6] = [CURSOR, icon & 0xFFFFFFFF]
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
                self.dispatch(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('panel renderer did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        for addr, width in self.writes:
            assert (self.STACK-152 <= addr <= self.STACK+8-width or
                    CURSOR <= addr <= self.r[2]-width or (addr, width) in ((KEY, 1), (IMAGE, 4)))
        assert CURSOR <= self.r[2] <= CURSOR+320 and self.r[2] % 8 == 0
        return (self.events, [self.get(p, 4) for p in range(CURSOR, self.r[2], 4)],
                self.get(KEY, 1), self.get(IMAGE, 4))


class PanelIconTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = struct.unpack_from('>258I', cls.rom, 0x21C098)
        src = (C/'src/game/generated_215960.c').read_text()
        start = src.index('Gfx *func_151EEBE8(Gfx *commands')
        cls.fragment = src[src.rindex('extern u8 D_800E0A94;', 0, start):src.index('\n}', start)+2]

    def test_linked_panel(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_215960.c.o', FN)
        self.assertEqual(len(refs), 27)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), self.words)
        for addr, n in ((ENTRY, 1032), (0x151EC3E8, 608), (LOAD, 648), (RECT, 700),
                        (FETCH, 240), (FREE, 476)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0 if addr >= 0x15000000 else addr-0x10000000
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])

    def test_caller_and_image_binding(self):
        self.assertEqual(struct.unpack_from('>3I', self.rom, 0x219AD4),
                         (0x0D47BAFA, 0x9045FFDC, 0x00408025))
        self.assertEqual(self.words[(0x151EEFCC-ENTRY)//4], 0x0C000000 | ((DRAW >> 2) & 0x3FFFFFF))

    def test_guest(self):
        for args in CASES:
            vm = PanelGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.words, *args), expected(*args), args)

    def test_native(self):
        fixtures = []
        for case in CASES:
            events, data, key, image = expected(*case)
            fixtures.append((*case, len(events), [[int(x) for x in e] for e in events],
                             len(data), data, key, image))
        source = """
#include <ultra64.h>
u32 func_1510D0EC(s32, s32 *, s32, s32);
Gfx *func_151E86E4(Gfx *, s32, s32, s32, s32, s32, s32, s32, s32, s32);
Gfx *func_151ED430(Gfx *, u8 *, s32, s32, s32, s32, f32, s32);
void func_10004074(void *);
""" + self.fragment + """
u8 D_800E0A94, D_800E0C85, D_7FB, D_887;
u32 D_8009013C;
static u16 table[] = ICONS;
static const struct {
    int icon;
    u32 key, image, size, mask, alpha;
    int count;
    u32 events[9][11];
    int words;
    u32 data[80], next, descriptor;
} cases[] = FIXTURES;
static Gfx output[42];
static int k, loads, calls, error;
static void record(u32 *words, int n) {
    if (calls >= cases[k].count) { error = 1; return; }
    for (int i=0; i<n; i++) if (cases[k].events[calls][i] != words[i]) error = 2;
    calls++;
}
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    int i = loads++;
    u32 args[] = {0x1510D0EC, id == (s32)&D_7FB ? 0x7FB : id == (s32)&D_887 ? 0x887 : 0};
    record(args, 2);
    if (extent || priority != 3 || retain) error = 3;
    return cases[k].mask & (1u << i) ? 0x80000000u : 0x80400000u + 4096*i;
}
Gfx *func_151E86E4(Gfx *p, s32 x, s32 y, s32 r, s32 b, s32 tile, s32 s, s32 t, s32 dx, s32 dy) {
    u32 args[] = {0x151E86E4, p-output-1, x, y, r, b, tile, s, t, dx, dy};
    record(args, 11);
    return p+3;
}
u32 func_1502B7F0(void **out, u32 depth, ...) {
    __builtin_va_list ap;
    __builtin_va_start(ap, depth);
    u32 args[] = {0x1502B7F0, __builtin_va_arg(ap, int)};
    __builtin_va_end(ap);
    record(args, 2);
    if (*out || depth != 1) error = 4;
    *out = cases[k].size ? table : NULL;
    return cases[k].size;
}
void func_10004074(void *p) {
    u32 args[] = {0x10004074, p != NULL, D_800E0C85, D_8009013C};
    record(args, 4);
    if (p != (cases[k].size ? table : NULL)) error = 5;
}
Gfx *func_151ED430(Gfx *p, u8 *desc, s32 x, s32 y, s32 w, s32 h, f32 scale, s32 flags) {
    if (desc != (u8 *)&D_8009013C) error = 6;
    u32 args[] = {0x151ED430, p-output-1, D_8009013C, x, y, w, h,
                  scale == 1.0f ? 0x3F800000 : 0, flags};
    record(args, 9);
    return p+2;
}
int run(void) {
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        loads = calls = error = 0;
        D_800E0A94 = cases[k].alpha;
        D_800E0C85 = cases[k].key;
        D_8009013C = cases[k].image;
        for (int i=0; i<42; i++) output[i].words.w0 = output[i].words.w1 = 0xA5A5A5A5;
        Gfx *result = func_151EEBE8(output+1, cases[k].icon);
        if (error || loads != 2 || calls != cases[k].count) return 1;
        if (result != output+1+cases[k].words/2) return 2;
        if (D_800E0C85 != cases[k].next || D_8009013C != cases[k].descriptor) return 3;
        for (int i=0; i<84; i++) {
            u32 expected = i>=2 && i<cases[k].words+2 ? cases[k].data[i-2] : 0xA5A5A5A5;
            if ((i%2 ? output[i/2].words.w1 : output[i/2].words.w0) != expected) return 4;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'panel.c', Path(temp)/'panel'
            src.write_text(source.replace('ICONS', array(ICONS)).replace('FIXTURES', array(fixtures))+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native panel case failed')
