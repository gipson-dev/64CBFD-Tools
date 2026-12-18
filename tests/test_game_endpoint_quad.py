"""Check endpoint callbacks through their own US dispatch table slots."""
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
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
from tools.tests.test_game_interpolated_quad import (
    ACTOR, ALLOC, BUFFER, CAMERA, CASES as SEGMENTS, COPY, OTHER, QuadGuest,
)
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "conker"
DISPATCH, TABLE, VIEWS = 0x1513DC04, 0x80089E1C, 0x800DBFF0
CASES = tuple(row[:5] for row in SEGMENTS) + (
    (1., .5, (8., 2., 3.), (8., 2., 3.), (-4., 5., 6.)),
    (6., 1., (0., 0., 0.), (2., 4., 8.), (2., 4., 8.)),
    (5., 1., (1., 2., 3.), (17., -3., 8.), (1., 2., 3.)),
    (2., .75, (1.25, 1.25, 7.), (9., 8., -2.), (4., 6., 10.)),
)


def single(x):
    return floating(bits(x))


def vertices(case):
    width, scale, start, target, camera = case[:5]
    start, target, camera = [list(map(single, v)) for v in (start, target, camera)]
    end = [single(x + single(single(y - x) * single(scale))) for x, y in zip(start, target)]
    for a, b in ((start, end), (end, start)):
        d = [single(y - x) for x, y in zip(a, b)]
        if len(case) > 5:
            threshold = single(case[5])
            x, y, z = (single(v * v) for v in d)
            length2 = single(single(x + y) + z)
            if length2 < single(threshold * threshold):
                weight = single(1 - single(single(math.sqrt(length2)) / threshold))
                d = [single(v + single(v * weight)) for v in d]
        ray = [single(x - y) for x, y in zip(a, camera)]
        cross = [single(single(d[i] * ray[j]) - single(ray[i] * d[j]))
                 for i, j in ((1, 2), (2, 0), (0, 1))]
        x, y, z = (single(v * v) for v in cross)
        norm = single(single(x + y) + z)
        factor = single(width / single(math.sqrt(norm))) if norm else 0
        for sign in (1, -1):
            yield [int(single(v + sign * single(c * factor))) & 65535
                   for v, c in zip(a, cross)] + [0]


class EndpointGuest(QuadGuest):
    def __init__(self, body, case, view, mode, phase=0, caller=None, *, entry, index):
        self.callback = entry
        slot = TABLE + 4 * index
        memory = {}
        for address, size in ((STACK - 208, 240), (ACTOR, 288), (CAMERA, 4 * 0x9A0),
                              (BUFFER, 128), (OTHER, 128), (slot, 4), (VIEWS, 4)):
            memory.update(dict.fromkeys(range(address, address + size), 0xAD))
        links = {entry + 4 * i: v for i, v in enumerate(body)} if caller else {}
        CameraRibbonOracle.__init__(self, caller or body, memory, phase=phase,
                                    entry=DISPATCH if caller else entry,
                                    args=(ACTOR, view), connected=links)
        self.view, self.mode = view, mode
        self.put(VIEWS, CAMERA, 4)
        self.put(slot, entry, 4)
        self.put(ACTOR + 115, index, 1)
        width, scale, start, end, camera = case[:5]
        for i, value in enumerate((width, scale, *start, *end)):
            self.put(ACTOR + 44 + i * 4, bits(value), 4)
        if len(case) > 5:
            self.put(ACTOR + 76, bits(case[5]), 4)
        if mode:
            for i, value in enumerate(camera):
                self.put(CAMERA + 0x9A0 * view + 0x2F8 + 4 * i, bits(value), 4)
        for i in range(64):
            self.put(ACTOR + 192 + i, i + 1, 1)
        if caller:
            self.r[16], self.r[6] = ACTOR, 0xDD000000 | (view & 65535)
            self.code = WindowCode(self.code, self)
            self.code.ends = (0x1513DC2C,)
            self.code[0x1513DC2C] = 0
        self.events.clear()

    def execute(self, word):
        if word & 0xFFFF003F == 0x46000007:
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31] ^ 0x80000000
        else:
            super().execute(word)

    def record_call(self, target):
        if target == self.callback:
            assert self.r[4:6] == [ACTOR, self.view & 0xFFFFFFFF]
        assert target in (self.callback, ALLOC, COPY)
        super().record_call(target)


def check(body, case, view, mode, phase=0, caller=None, *, entry, index):
    vm = EndpointGuest(body, case, view, mode, phase, caller, entry=entry, index=index)
    try:
        vm.run()
    except WindowBoundary:
        assert caller and vm.r[16] == ACTOR and vm.r[29] == STACK + phase
        assert vm.f[20:] == vm.saved_f
    else:
        assert not caller
    assert vm.calls == ([entry] if caller else []) + [ALLOC] + ([COPY] * 2 if mode >= 2 else [])
    assert vm.r[2] == (BUFFER if mode else 0)
    main, alternate = [bytearray([0xAD] * 128) for _ in range(2)]
    if mode >= 2:
        main[:64] = bytes(range(1, 65))
        if mode == 2:
            main[64:] = main[:64]
        else:
            alternate[64:] = bytes([99, *range(2, 65)])
    if mode:
        for i, v in enumerate(vertices(case)):
            struct.pack_into(">4H", main, 16 * i, *v)
    for base, expected in ((BUFFER, main), (OTHER, alternate)):
        actual = bytes(vm.get(base + i, 1) for i in range(128))
        assert actual == expected, (case, view, mode, actual.hex(), expected.hex())
    return vm


class EndpointQuadTests(unittest.TestCase):
    cases = CASES
    words = 273
    entry = 0x15197C10
    index = 9
    owner = 'generated_1C2C60'
    rom_offset = 0x1C50C0

    def run_case(self, case, view, mode, phase=0, caller=None):
        return check(self.code, case, view, mode, phase, caller,
                     entry=self.entry, index=self.index)

    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from(f'>{cls.words}I', cls.rom, cls.rom_offset))
        cls.caller = list(struct.unpack_from('>10I', cls.rom, 0x16B0B4))
        cls.symbol = f'func_{cls.entry:08X}'
        source = (C/f'src/game/{cls.owner}.c').read_text()
        pos = source.index(f'Vtx *{cls.symbol}(')
        cls.fragment = source[source.rindex('extern struct108 *D_800DBFF0;', 0, pos):source.index('\n}', pos)+2]

    def test_word_guards(self):
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == self.symbol for r in csv.DictReader(ledger)))

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms[self.symbol], self.entry)
        pos = elf_slot_offset(self.elf, self.entry, self.words * 4)
        self.assertEqual(self.elf[pos:pos+self.words * 4], self.rom[self.rom_offset:self.rom_offset+self.words * 4])
        data, refs = payload(C/f'build/src/game/{self.owner}.c.o', self.symbol)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 5)
        pos = elf_slot_offset(self.elf, TABLE + self.index * 4, 4)
        self.assertEqual(struct.unpack_from('>I', self.elf, pos)[0], self.entry)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22E8DC + self.index * 4)[0], self.entry)
        # Check the dispatcher slot lookup and sign extension against both images.
        call = elf_slot_offset(self.elf, 0x1513DC04, 40)
        self.assertEqual(self.elf[call:call+40], self.rom[0x16B0B4:0x16B0DC])
        self.assertEqual(struct.unpack_from('>10I', self.rom, 0x16B0B4),
                         (0x920D0073, 0x3C198009, 0x00062C00, 0x000D6080, 0x032CC821,
                          0x8F399E1C, 0x00055C03, 0x01602825, 0x0320F809, 0x02002025))

    def test_paths(self):
        visited = set()
        for case in self.cases:
            for mode in range(4):
                for view in (range(4) if mode else (-32768, -1, 0, 32767)):
                    for phase in (0, 8):
                        direct = self.run_case(case, view, mode, phase)
                        self.run_case(case, view, mode, phase, self.caller)
                        visited.update(direct.visits)
        self.assertEqual(len(visited), self.words)

    def test_native(self):
        rows = []
        for case in self.cases:
            width, scale, start, end, camera = case[:5]
            for mode in range(4):
                view = mode if mode else -1
                model = self.run_case(case, view, mode)
                values = [bits(v) for v in (width, scale, *start, *end, *camera)]
                values.append(bits(case[5] if len(case) > 5 else 0))
                coords = [model.get(BUFFER+16*i+2*j, 2) for i in range(4) for j in range(4)]
                rows.append((view, mode, values, coords))
        source = '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'
        source += 'void func_151D5D60(void *, s16, s32, Vtx **, u8 *);\n'
        source += self.fragment+"""
static const struct Row {
    s16 view;
    int mode;
    u32 inputs[12];
    u16 coords[16];
} rows[] = """+array(rows)+""";
static const struct Row *row;
static u8 actor[288] __attribute__((aligned(8)));
static Vtx vertices[8], other[8];
static struct108 cameras[4];
struct108 *D_800DBFF0 = cameras;
static int stage, failed;
static f32 number(u32 v) { union {u32 u; f32 f;} x={v}; return x.f; }
f32 sqrtf(f32 v) { __asm__("sqrtss %1,%0" : "=x"(v) : "x"(v)); return v; }
void func_151D5D60(void *slots,s16 view,s32 size,Vtx **cursor,u8 *fresh) {
    if(stage++ || slots!=actor+256 || view!=row->view || size!=64) failed=1;
    *cursor=row->mode ? vertices : NULL;
    *fresh=row->mode>=2;
    if(row->mode) ((Vtx **)slots)[row->view]=vertices;
}
void *memcpy(void *out,const void *in,size_t n) {
    u8 *expected=(u8 *)vertices;
    if(stage==2) expected=(u8 *)(row->mode==3?other:vertices)+64;
    if((stage!=1 && stage!=2) || row->mode<2 || out!=expected || in!=actor+192 || n!=64) {
        failed=2; return out;
    }
    for(int i=0;i<64;i++) expected[i]=actor[192+i];
    if(stage++==1 && row->mode==3) {
        ((Vtx **)(actor+256))[row->view]=other;
        actor[192]=99;
    }
    return out;
}
static int run(void) {
    for(row=rows;row<rows+sizeof(rows)/sizeof(*rows);row++) {
        stage=failed=0;
        for(int i=0;i<128;i++) ((u8 *)vertices)[i]=((u8 *)other)[i]=0xAD;
        for(int i=0;i<64;i++) actor[192+i]=i+1;
        for(int i=0;i<8;i++) ((f32 *)(actor+44))[i]=number(row->inputs[i]);
        ((f32 *)(actor+44))[8]=number(row->inputs[11]);
        if(row->mode){
            cameras[row->view].unk2F8=number(row->inputs[8]);
            cameras[row->view].unk2FC=number(row->inputs[9]);
            cameras[row->view].unk300=number(row->inputs[10]);
        }
        Vtx *result=CALLBACK(actor,row->view);
        if(failed || stage!=(row->mode>=2?3:1) || result!=(row->mode?vertices:NULL)) return 1;
        for(int i=0;i<128;i++) {
            u8 main=0xAD, alternate=0xAD;
            if(row->mode>=2 && i<64) main=i+1;
            if(i>=64 && row->mode==2) main=i-63;
            if(i>=64 && row->mode==3) alternate=i==64?99:i-63;
            if(i<64 && i%16<8 && row->mode) main=row->coords[(i/16)*4+(i%16)/2]>>(8*(i%2));
            if(((u8 *)vertices)[i]!=main || ((u8 *)other)[i]!=alternate) return 2;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'quad.c', Path(temp)/'quad'
            src.write_text(source.replace('CALLBACK', self.symbol) + START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)


class DualPointEndpointQuadTests(EndpointQuadTests):
    entry = 0x1518EB10
    index = 6
    owner = 'generated_1BA1D0'
    rom_offset = 0x1BBFC0


class ShortSegmentQuadTests(EndpointQuadTests):
    entry = 0x1514A6A0
    index = 4
    owner = 'generated_176A00'
    rom_offset = 0x177B50
    words = 303
    cases = tuple(row + (threshold,) for row in CASES for threshold in (0., 5., 64.)) + (
        CASES[0] + (-10.,),
        # Rounding after normalization changes Y from 2 to 1 with the adjustment.
        (2., 1., (0., 0., 0.), (1., 0., 0.), (0., 0., 13.), 64.),
    )

    def test_word_guards(self):
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == self.symbol]
        self.assertEqual(len(rows), 11)
        raw = self.code.copy()
        for row in rows:
            i = int(row['offset'], 0) // 4
            self.assertEqual(self.code[i], int(row['replacement'], 0))
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), ('-', '-'))
            raw[i] = int(row['expected'], 0)
        self.assertEqual(raw[93:95], [0xE7B40068, 0xE7B60064])
        self.assertEqual(self.code, raw[:93] + raw[95:105] + raw[93:95] + raw[105:])
        # The intervening FP arithmetic cannot write memory, f20 or f22.
        for op in raw[95:105]:
            if op:
                self.assertEqual(op >> 21, 0x230)
                self.assertIn(op & 63, (0, 1, 2, 3))
                self.assertNotIn(op >> 6 & 31, (20, 22))
