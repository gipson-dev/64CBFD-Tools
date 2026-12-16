"""Compare tiled image commands and resource reuse against US MIPS and native SDK32."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed, bits, floating
from tools.tests.test_game_channel_dispatch import DispatchGuest, array
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY, SETUP, LOAD = 'func_151ED430', 0x151ED430, 0x151ED29C, 0x1510D0EC
IMAGE, OUT, TABLE = 0x200000, 0x300000, 0x8009DEB0
SX, SY = 0x8008FE1C, 0x8008FE20
TABLES = bytes([3, 1, 0, 0, 2, 1, 0, 0, 1, 1, 2, 2, 2, 2, 2, 3])
SYNC = [0xE7000000, 0]
# Width, height, format and texel size from the descriptor.
TILES = ((16, 16, 4, 0), (31, 13, 3, 1), (32, 32, 0, 2),
         (16, 32, 0, 3), (64, 48, 2, 2), (0, 1, 0, 0))
# Position, columns, rows, scale, resource offset, horizontal/vertical factors.
GRIDS = ((148, 96, 1, 2, 1., 0, 1., 1.), (12, 7, 2, 3, .5, 3, 1.5, .75),
         (-8, -11, 3, 2, 1.5, -1, 1., 1.5), (103, 0, 1, 3, -1., 1, .5, 1.),
         (-19, 26, 2, 2, .75, 0, 1., 1.), (9, 7, 0, 3, 1., 2, 1., 1.),
         (9, 7, 2, 0, 1., 2, 1., 1.), (9, 7, -1, 2, 1., 0, 1., 1.),
         (9, 7, 2, -1, 1., 0, 1., 1.), (6, 8, 2, 3, 2., -4, .5, 1.))
# Returned byte count, first-load address. Zero and the failure sentinel differ.
RESOURCES = ((4096, 0x80400000), (4097, 0x80500000), (8192, 0x80400000),
             (0, 0x80000000), (4097, 0), (12288, 0x80000000))
CASES = list(itertools.product(TILES, GRIDS, RESOURCES))


def short(v):
    return ((v & 65535) ^ 32768)-32768


def pair(a, b):
    return (a & 65535) << 16 | (b & 65535)


def clip(x, y):
    return (max(0, short(x)) & 4095) << 12 | (max(0, short(y)) & 4095)


def expected(tile, grid, resource):
    w, h, fmt, size = tile
    x, y, cols, rows, scale, offset, sx, sy = grid
    # The first two formats use packed load units.
    length = (w*h+TABLES[size]) >> TABLES[4+size]
    stride = (length << size) >> 1
    mask_x, mask_y = max(1, (w-1).bit_length()), max(1, (h-1).bit_length())
    kind = fmt << 21 | TABLES[12+size] << 19
    line = (TABLES[8+size]*w + 7)//8
    data = SYNC + [0xF5000000 | kind, 0x07000000,
                   0xF5000000 | fmt << 21 | size << 19 | line << 9,
                   0x80200 | mask_y << 14 | mask_x << 4,
                   0xF2000000, ((w-1)*4 & 4095) << 12 | ((h-1)*4 & 4095)]
    fx, fy = sx*(1. if offset < 0 else scale), sy*scale
    dx, dy = int(1024/fx), int(1024/fy)
    tw, th = int(w*fx), int(h*fy)
    left, top = int(x*sx) - (tw*cols)//2, int(y*sy) - (th*rows)//2
    index, fetches = 0x374 + max(offset, 0), []
    address = left_in_block = 0
    for col in range(cols):
        for row in range(rows):
            if not left_in_block:
                remaining, address = resource if not fetches else (4096, 0x80600000+0x2000*len(fetches))
                # A partial final tile still uses the current resource.
                excess = max(0, remaining-4096)
                left_in_block = 1 + ((excess+stride-1)//stride if stride else (rows*cols if excess else 0))
                fetches.append(index)
                index += 1
            if address != 0x80000000:
                xl, yl = (left+col*tw)*4, (top+row*th)*4
                s = -(min(xl, 0)*short(dx)//128)
                t = -(min(yl, 0)*short(dy)//128)
                data.extend(SYNC + [0xFD000000 | kind, address, 0xF3000000,
                                    0x07000000 | (min(length-1, 2047) & 4095) << 12,
                                    0xE4000000 | clip(xl+tw*4, yl+th*4), clip(xl, yl),
                                    0xE1000000, pair(s, t), 0xF1000000, pair(dx, dy)])
            left_in_block -= 1
            if address:
                address += stride
    return fetches, data+SYNC


class GridGuest(DispatchGuest):
    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        rd, fd, fn = w >> 11 & 31, w >> 6 & 31, w & 63
        if op == 0 and fn == 25:
            self.lo = self.r[rs]*self.r[rt] & 0xFFFFFFFF
        elif op == 0 and fn == 18:
            self.r[rd] = self.lo
        elif op == 37:
            self.r[rt] = self.get((self.r[rs]+half(w)) & 0xFFFFFFFF, 2)
        elif op == 17 and rs == 16 and fn in (2, 3, 6):
            a, b = floating(self.f[rd]), floating(self.f[rt])
            self.f[fd] = bits(a*b if fn == 2 else a/b) if fn != 6 else self.f[rd]
        else:
            super().execute(w)

    def simulate(self, rom, tile, grid, resource):
        x, y, cols, rows, scale, offset, sx, sy = grid
        self.memory.update(enumerate(TABLES, TABLE))
        self.memory.update(enumerate(struct.pack('>I2xHHBB', 0x374, *tile), IMAGE))
        self.memory.update(enumerate(bytes([165])*400, OUT))
        self.memory.update(enumerate(bytes([165])*200, self.STACK-200))
        self.put(SX, bits(sx), 4)
        self.put(SY, bits(sy), 4)
        for j, v in enumerate((cols, rows, bits(scale), offset)):
            self.put(self.STACK+16+4*j, v & 0xFFFFFFFF, 4)
        self.r[4:8] = [OUT, IMAGE, x & 0xFFFFFFFF, y & 0xFFFFFFFF]
        self.writes.clear()
        pc = ENTRY
        for _ in range(6000):
            assert SETUP <= pc < ENTRY+1244 and pc % 4 == 0
            w, delay = struct.unpack_from('>2I', rom, 0x21A8E0+pc-ENTRY)
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 6, 7, 20, 21):
                if op == 1:
                    assert rt in (0, 1)
                    take = (signed(self.r[rs]) >= 0) == (rt == 1)
                elif op in (6, 7):
                    take = (signed(self.r[rs]) > 0) == (op == 7)
                else:
                    take = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                if take or op < 20:
                    self.execute(delay)
                pc += 4+4*half(w) if take else 8
            elif w == 0x03E00008:
                dest = self.r[31]
                self.execute(delay)
                if pc >= ENTRY:
                    break
                pc = dest
            elif op == 3:
                target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
                self.r[31] = pc+8
                self.execute(delay)
                assert self.r[29] == self.STACK-200
                if target == SETUP:
                    assert self.r[4:7] == [OUT, IMAGE, self.STACK-24]
                    pc = SETUP
                    continue
                assert target == LOAD and self.r[5:8] == [self.STACK-48, 3, 0]
                index = len(self.events)
                size, address = resource if not index else (4096, 0x80600000+0x2000*index)
                self.events.append(self.r[4])
                self.put(self.r[5], size, 4)
                for i in (*range(1, 16), 24, 25):
                    self.r[i] = 0xCAFE0000+i
                self.r[2] = address
                pc += 8
            else:
                self.execute(w)
                pc += 4
        else:
            raise AssertionError('grid did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert OUT <= self.r[2] <= OUT+400 and self.r[2] % 8 == 0
        for addr, width in self.writes:
            assert self.STACK-200 <= addr <= self.STACK-width or OUT <= addr <= self.r[2]-width
        return self.events, [self.get(p, 4) for p in range(OUT, self.r[2], 4)]


class GridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        src = (C/'src/game/generated_215960.c').read_text()
        start = src.index('Gfx *func_151ED430(Gfx *commands')
        tile = src.index('#define TILE_151ED29C_ALIAS')
        cls.fragment = src[src.rindex('#ifdef __GNUC__', 0, tile):src.index('\n}', start)+2]

    def test_linked_grid(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_215960.c.o', FN)
        self.assertEqual(len(refs), 8)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), struct.unpack_from('>311I', self.rom, 0x21A8E0))
        for addr, n in ((ENTRY, 1244), (SETUP, 404), (LOAD, 648)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])
        self.assertEqual(self.rom[0x242970:0x242980], TABLES)

    def test_exact_caller_windows(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        for pc in (0x151EC2C0, 0x151EC310, 0x151EC380, 0x151EC5C4, 0x151EC878,
                   0x151EC91C, 0x151ECB04, 0x151ECBE0, 0x151ECE70, 0x151ECEE0,
                   0x151ECF74, 0x151ED12C, 0x151ED1C0, 0x151EEFCC):
            pos = pc-0x15000000+0x2D4B0
            start = elf_slot_offset(elf, pc-32, 44)
            self.assertEqual(elf[start:start+44], self.rom[pos-32:pos+12])
            self.assertEqual(struct.unpack_from('>I', self.rom, pos)[0],
                             0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))

    def test_guest(self):
        for args in CASES:
            vm = GridGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.rom, *args), expected(*args), args)

    def test_native(self):
        fixtures = []
        for tile, grid, resource in CASES:
            events, data = expected(tile, grid, resource)
            fixtures.append((*tile, *grid, *resource, len(events), events or [0], len(data), data))
        source = """
#include <ultra64.h>
u32 func_1510D0EC(s32, s32 *, s32, s32);
f32 D_8008FE1C, D_8008FE20;
""" + self.fragment + """
u8 D_8009DEB0[4] = {3, 1, 0, 0}, D_8009DEB4[4] = {2, 1, 0, 0};
u8 D_8009DEB8[4] = {1, 1, 2, 2}, D_8009DEBC[4] = {2, 2, 2, 3};
static const struct {
    int w, h, fmt, size, x, y, cols, rows;
    float scale;
    int offset;
    float sx, sy;
    int bytes;
    u32 address;
    int count, loads[6], words;
    u32 data[84];
} cases[] = FIXTURES;
static Gfx output[44];
static int k, calls, error;
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    int i = calls++;
    if (i >= cases[k].count || id != cases[k].loads[i] || priority != 3 || retain) error = 1;
    *extent = i ? 4096 : cases[k].bytes;
    return i ? 0x80600000u + 0x2000*i : cases[k].address;
}
int run(void) {
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        u32 image[3] = {0x374, 0, 0};
        TextureTile151ED29C *tile = (TextureTile151ED29C *)image;
        tile->width = cases[k].w;
        tile->height = cases[k].h;
        tile->format = cases[k].fmt;
        tile->size = cases[k].size;
        D_8008FE1C = cases[k].sx;
        D_8008FE20 = cases[k].sy;
        calls = error = 0;
        for (int j=0; j<44; j++) output[j].words.w0 = output[j].words.w1 = 0xA5A5A5A5;
        Gfx *end = func_151ED430(output+1, (u8 *)image, cases[k].x, cases[k].y,
                                 cases[k].cols, cases[k].rows, cases[k].scale, cases[k].offset);
        if (error || calls != cases[k].count) return 1;
        if (end != output+1+cases[k].words/2) return 2;
        for (int j=0; j<88; j++) {
            u32 value = j>=2 && j<cases[k].words+2 ? cases[k].data[j-2] : 0xA5A5A5A5;
            if ((j%2 ? output[j/2].words.w1 : output[j/2].words.w0) != value) return 3;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'grid.c', Path(temp)/'grid'
            src.write_text(source.replace('FIXTURES', array(fixtures))+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native grid case failed')
