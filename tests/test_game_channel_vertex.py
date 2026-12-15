"""Validate the channel vertex emitter against the original instructions and ABI."""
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
from tools.tests.test_game_look_at_match import MatrixGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN, ENTRY = 'func_1500AF08', 0x1500AF08
RNG = 0x151EF610
SCENE, BUFFER = 0x200000, 0x300000
PAIRS, PRESETS, STATE, MASK = 0x800BE438, 0x800DDBC0, 0x800DDBD0, 0x800DDC00
CALLERS = [(0x1500B1F4, 111, 0x1500B364), (0x1500B3B0, 217, 0x1500B668),
           (0x1500B714, 120, 0x1500B85C), (0x1500B8F4, 113, 0x1500BA60),
           (0x1500BAB8, 113, 0x1500BC24), (0x1500BC7C, 113, 0x1500BDE8)]


def half(value):
    return ((value & 65535) ^ 32768) - 32768


class VertexGuest(MatrixGuest):
    """Model integer shifts, comparisons and signed division with its remainder."""

    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        rd, shift, fn = w >> 11 & 31, w >> 6 & 31, w & 63
        a, b = self.r[rs], self.r[rt]
        if op == 10:
            self.r[rt] = int(signed(a) < half(w))
        elif op == 0 and fn == 26:
            super().execute(w)
            self.hi = (signed(a) - signed(self.lo)*signed(b)) & 0xFFFFFFFF
        elif op == 0 and fn in (3, 4, 16, 36, 43):
            if fn == 16:
                self.r[rd] = self.hi
            else:
                self.r[rd] = {3: signed(b) >> shift, 4: b << (a & 31),
                              36: a & b, 43: int(a < b)}[fn] & 0xFFFFFFFF
        else:
            super().execute(w)

    def public_writes(self):
        return [(a, n) for a, n in self.writes if not self.STACK-48 <= a <= self.STACK+16-n]

    def call(self, target):
        assert target == RNG and self.r[29] == self.STACK-48
        i = len(self.events)
        assert i < self.calls and self.public_writes() == self.expected[:7+i]
        self.events.append(self.r[31]-8)
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xBAAD0000+j
        self.r[2] = self.rolls[i] & 0xFFFFFFFF

    def simulate(self, code, index, limit, channel, mode, spread, extra, sequence):
        mask = 1 << channel if mode == 3 else 0
        self.r[4:8] = [index & 0xFFFFFFFF, channel, 0xF9, 0x10018000]
        for i, value in enumerate([0xCAFE7FFF, -65539, spread, 0x1FE, sequence]):
            self.put(self.STACK+16+i*4, value, 4)
        self.put(0x800B0DF0, SCENE, 4)
        self.put(SCENE+24, limit, 2)
        end = (limit-1) & 0xFFFFFFFF
        emit = self.r[4] < end
        self.expected = []
        self.rolls = (-32003, 24071)
        self.calls = (1+extra) if emit and spread else 0
        if emit:
            self.put(0x800DDD18, BUFFER, 4)
            self.put(STATE+channel, mode, 1)
            self.put(MASK, mask, 4)
            self.put(PRESETS+channel, 7, 1)
            self.put(0x80095CE0+70, 8 | (4*extra), 1)
            self.put(PAIRS+4*channel, -31017, 2)
            self.put(PAIRS+4*channel+2, 11233, 2)
            dest = BUFFER+14*index
            self.put(dest, 0xA5A5A5A5A5A5A5A5A5A5A5A5A5A5, 14)
            self.expected = [(dest+j, 2 if j < 6 else 1) for j in (0, 2, 4, 7, 6, 10, 8, 12, 13)]
        pc = 0
        for _ in range(1000):
            self.visits.add(pc)
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 20, 21):
                a, b = self.r[rs], self.r[rt]
                take = (a == b) if op in (4, 20) else (a != b)
                if take or op not in (20, 21):
                    self.visits.add(pc+1)
                    self.execute(code[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(code[pc+1])
                if op != 3:
                    break
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('vertex emitter did not return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        assert self.events == [0x1500B05C, 0x1500B120][:self.calls]
        assert self.public_writes() == self.expected
        assert self.r[2] == (index+1 if emit else end)
        if emit:
            selector = 60 if mode < 2 else 4*channel + (sequence & 1 if mask else index & 3)
            scale = half(256 - 32003 % abs(spread)) if spread else 256
            other = half(scale+4*(24071 % abs(spread))) if extra and spread else scale
            block = bytes(self.get(dest+j, 1) for j in range(14))
            assert struct.unpack('>hhh8B', block) == (
                -32768, 32767, -3, 32 | channel, selector, 7, 165, 254, 165,
                (-31017*scale >> 10) & 255, (11233*other >> 10) & 255)
        return self.visits


class VertexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>187I', cls.rom, 0x383B8)
        source = (C/'src/game_36680.c').read_text()
        types = (C/'include/structs.h').read_text()
        start = types.rindex('typedef struct {', 0, types.index('} struct104;'))
        cls.fragment = """
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef signed int s32;
typedef unsigned int u32;
"""
        cls.fragment += types[start:types.index('} struct104;')+len('} struct104;')]
        cls.fragment += '\n' + source[source.index('typedef struct { u8 flags, value;'):
                                      source.index('extern u16 D_800BE478')]
        cls.fragment += '\nstruct104 *D_800B0DF0;\ns32 D_800DDC00;\ns32 func_1500AF08();\n'
        start = source.rindex('typedef struct {', 0, source.index('} ChannelVertex36680;'))
        cls.fragment += source[start:source.index('/* Emit weighted vertices', start)]

    def test_linked_slot_and_bindings(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        data, refs = payload(C/'build/src/game_36680.c.o', FN)
        self.assertEqual(len(refs), 22)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.gold)
        for addr, words, site in [(ENTRY, 187, None), (RNG, 12, None), *CALLERS]:
            pos = elf_slot_offset(elf, addr, words*4)
            rom = addr-0x15000000+0x2D4B0
            if site:
                call, = struct.unpack_from('>I', self.rom, rom+site-addr)
                self.assertEqual(call, 0x0C000000 | (ENTRY >> 2 & 0x3FFFFFF))
            if addr != 0x1500B3B0:
                self.assertEqual(elf[pos:pos+words*4], self.rom[rom:rom+words*4])

    def test_guest_capacity_selectors_and_scales(self):
        visits = set()
        for args in itertools.product([(0, 0), (0, 1), (2, 4), (3, 4), (4, 4), (-1, 4),
                                       (65533, 65535)], (0, 3, 15), range(4),
                                      (0, -1, 128, -777, 32768), (0, 1), (0, 3)):
            vm = VertexGuest([0., 0., 0.])
            visits.update(vm.simulate(self.gold, *args[0], *args[1:]))
        self.assertEqual(set(range(187))-visits, {19, 60, 117, 123, 151, 157})

    def test_native_vertices(self):
        fixture = self.fragment + """
struct104 scene;
ChannelVertex36680 vertices[8], *D_800DDD18 = vertices;
ChannelPreset36680 D_80095CE0[8];
u8 D_800DDBD0[16], D_800DDBC0[16];
s16 D_800BE438[16][2];
static int rolls;
s32 func_151EF610(void) {
    return rolls++ ? 24071 : -32003;
}

int run(void) {
    const int spreads[] = {0, -1, 128, -777, 32768};
    D_800B0DF0 = &scene;
    if (sizeof(vertices[0]) != 14 || sizeof(ChannelPreset36680) != 10) return 1;
    *(u16 *)scene.pad18 = 6;
    for (int c = 0; c < 16; ++c) for (int i = -1; i <= 6; ++i)
    for (int m = 0; m <= 3; ++m) for (int k = 0; k < 5; ++k)
    for (int extra = 0; extra < 2; ++extra) {
        int spread = spreads[k];
        D_800DDBD0[c] = m;
        D_800DDC00 = m == 3 ? 1 << c : 0;
        D_800DDBC0[c] = 7;
        D_80095CE0[7].flags = 8 + 4*extra;
        D_800BE438[c][0] = -31017;
        D_800BE438[c][1] = 11233;
        for (unsigned j = 0; j < sizeof(vertices); ++j) ((u8 *)vertices)[j] = 0xA5;
        rolls = 0;
        int result = func_1500AF08(i, c, -7, -32768, 0x12347FFF, -65539, spread, 510, 3);
        int write = i >= 0 && i < 5;
        if (result != (write ? i+1 : 5)) return 2;
        if (rolls != (write && spread ? 1+extra : 0)) return 3;
        for (unsigned j = 0; j < sizeof(vertices); ++j)
            if ((!write || (int)(j/14) != i) && ((u8 *)vertices)[j] != 0xA5) return 4;
        if (!write) continue;
        ChannelVertex36680 *v = vertices+i;
        if (v->x != -32768 || v->y != 32767 || v->z != -3) return 5;
        if (v->flags != 254 || v->texture != 32+c || v->preset != 7) return 6;
        if (v->retained09 != 165 || v->retained0B != 165) return 7;
        if (v->selector != (m < 2 ? 60 : 4*c + (m == 3 ? 1 : i%4))) return 8;
        int scale = 256 - (spread ? 32003 % spread : 0);
        if (v->first != (u8)((-31017*scale) >> 10)) return 9;
        if (extra && spread) scale = (s16)(scale+4*(24071 % spread));
        if (v->second != (u8)((11233*scale) >> 10)) return 10;
    }
    return 0;
}
"""
        src = self.path/'native.c'
        src.write_text(fixture + START)
        binary = self.path/'native'
        proc = subprocess.run([*native_command('-O2'), '-fno-strict-aliasing', '-mstackrealign', '-std=gnu11',
                               str(src), '-o', str(binary)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=10)
        self.assertEqual(result.returncode, 0, 'native vertex fixture failed')
