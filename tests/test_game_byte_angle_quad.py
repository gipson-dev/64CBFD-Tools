"""Check slot 5, byte angle conversion and vertex flags against US code."""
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
from tools.tests.test_game_endpoint_quad import EndpointGuest, TABLE, single
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_character_effect_pair import WindowBoundary
from tools.tests.test_game_interpolated_quad import (
    ACTOR, ALLOC, BUFFER, COPY, OTHER,
)
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "conker"
ENTRY, SIN, COS = 0x1518E73C, 0x15048A40, 0x150489B0
LIMIT, SCALE = 0x3FC90FDB, 0x4222F983
# Width, height, position, target, view basis, projection scale, tilt factor.
CASES = (
    (9., 4., (1., 2., 3.), (5., 7., 3.), (1., 0.), .5, .25),
    (5., 12., (8., 7., 5.), (3., 1., 6.), (1., .5), .2, .75),
    (4., 1., (2., 3., 7.), (2., 8., 7.), (.5, -.5), 1., 1.),
    (7., 11., (-4., 2., 3.), (4., 2., 8.), (0., 1.), 2., 4.),
    (-8., 3., (4., 3., -1.), (0., 8., 2.), (.75, .25), -1., 2.),
    (14.5, 6., (8.1, -.3, 3.7), (7., -3., 1.5), (.8, .6), .1, .25),
    (15., -3., (-7., 4., -9.), (-3., 0., 2.), (0., 1.), .75, -2.),
    # The signed conversion truncates first. Exercise -1, fractions, the retry and overflow.
    *((6., 11., (1., 2., 3.), (2., 2., 3.), (1., 0.), 1., factor)
      for factor in (.01, .024543693, .025, -6.75, -6.0e7, -1.2e8)),
)


def model(case):
    width, height, start, end, basis, scale, tilt = case
    x, y, z = map(single, start)
    u, v = map(single, basis)
    dx, dz = single(single(end[0]) - x), single(single(end[2]) - z)
    projected = single(single(single(u * dx) - single(v * dz)) * single(scale))
    theta = min(single(single(math.sqrt(abs(projected))) * single(tilt)), single(math.pi / 2))
    if projected >= 0:
        theta = -theta
    scaled = single(theta * floating(SCALE))
    integer = math.trunc(scaled)
    phase = integer & 255 if 0 <= integer < 2**32 else 255
    # Supply the same controlled pair to MIPS and native C.
    sine, cosine = single(math.sin(phase * math.tau / 256)), single(math.cos(phase * math.tau / 256))
    coords = []
    for side, upper in ((1, False), (-1, False), (-1, True), (1, True)):
        offset = single(side * width * cosine)
        vertical = y
        if upper:
            offset = single(offset - single(height * sine))
            vertical = single(y + single(height * cosine))
        vertical = single(vertical + single(side * width * sine))
        xyz = single(x + single(u * offset)), vertical, single(z - single(v * offset))
        coords.append([int(n) & 65535 for n in xyz])
    return (phase, bits(sine), bits(cosine)), coords


class ByteAngleGuest(EndpointGuest):
    def __init__(self, body, case, view, mode, phase, caller):
        super().__init__(body, (*case[:4], (0., 0., 0.)), view, mode, phase, caller,
                         entry=ENTRY, index=5)
        self.trig, self.coords = model(case)
        self.fcsr = self.initial_fcsr = 0x04 | (phase >> 2)
        self.basis = (0x800DD1E8 + view * 4, 0x800DD1D8 + view * 4)
        if mode:
            for addr in (*self.basis, 0x800BE9A8, ACTOR + 352, 0x800A7B60, 0x800A7B64):
                self.memory.update(dict.fromkeys(range(addr, addr + 4), 0))
            for addr, value in zip((*self.basis, 0x800BE9A8, ACTOR + 352), (*case[4], *case[5:])):
                self.put(addr, bits(value), 4)
            self.put(0x800A7B60, LIMIT, 4)
            self.put(0x800A7B64, SCALE, 4)
        self.events.clear()

    def record_call(self, target):
        if target in (SIN, COS):
            self.calls.append(target)
        else:
            super().record_call(target)

    def hook(self, target):
        if target not in (SIN, COS):
            return super().hook(target)
        assert self.fcsr == self.initial_fcsr
        assert self.r[4] == self.trig[0], (target, self.r[4], self.trig)
        if target == COS and self.mode == 3:
            for addr, value in zip(self.basis, (-.25, .75)):
                self.put(addr, bits(value), 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBABE0000 + i
        self.f[:20] = [0xABCD0000 + i for i in range(20)]
        self.f[0] = self.trig[1 if target == SIN else 2]


def check(body, case, view, mode, phase=0, caller=None):
    vm = ByteAngleGuest(body, case, view, mode, phase, caller)
    try:
        vm.run()
    except WindowBoundary:
        assert caller and vm.r[16] == ACTOR and vm.r[29] == STACK + phase
        assert vm.f[20:] == vm.saved_f
    else:
        assert not caller
    assert vm.calls == (([ENTRY] if caller else []) + [ALLOC] +
                        ([COPY] * 2 if mode >= 2 else []) + ([SIN, COS] if mode else []))
    assert vm.fcsr == vm.initial_fcsr
    assert vm.r[2] == (BUFFER if mode else 0)
    main, alternate = [bytearray([0xAD] * 128) for _ in range(2)]
    if mode >= 2:
        main[:64] = bytes(range(1, 65))
        if mode == 2:
            main[64:] = main[:64]
        else:
            alternate[64:] = bytes([99, *range(2, 65)])
    if mode:
        for i, v in enumerate(vm.coords):
            struct.pack_into(">3H", main, 16 * i, *v)
    for base, expected in ((BUFFER, main), (OTHER, alternate)):
        actual = bytes(vm.get(base + i, 1) for i in range(128))
        assert actual == expected, (case, view, mode, actual.hex(), expected.hex())
    return vm


class ByteAngleQuadTests(unittest.TestCase):
    entry = ENTRY
    index = 5
    owner = 'generated_1BA1D0'
    rom_offset = 0x1BBBEC

    def run_case(self, case, view, mode, phase=0, caller=None):
        return check(self.code, case, view, mode, phase, caller)

    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from('>245I', cls.rom, cls.rom_offset))
        cls.caller = list(struct.unpack_from('>10I', cls.rom, 0x16B0B4))
        cls.symbol = f'func_{cls.entry:08X}'
        source = (C/f'src/game/{cls.owner}.c').read_text()
        pos = source.index(f'Vtx *{cls.symbol}(')
        cls.fragment = source[source.rindex('extern f32 D_800DD1E8[];', 0, pos):source.index('\n}', pos)+2]

        cls.raw = cls.code.copy()
        with (C/'retail_word_patches.us.csv').open() as ledger:
            cls.guards = [r for r in csv.DictReader(ledger) if r['function'] == cls.symbol]
        for row in cls.guards:
            i = int(row['offset'], 0) // 4
            assert cls.raw[i] == int(row['replacement'], 0)
            cls.raw[i] = int(row['expected'], 0)

    def test_guards(self):
        self.assertEqual([int(r['offset'], 0) // 4 for r in self.guards],
                         [54, 116, 119, 122, 123, 124, 125, 126, 127])
        self.assertEqual(self.raw[54], 0x46124102)
        self.assertEqual(self.code[54], 0x46089102)
        self.assertEqual((self.raw[116], self.raw[119]), (0xA3AA003E, 0x93A4003E))
        self.assertEqual((self.code[116], self.code[119]), (0xAFAA0038, 0x8FA40038))
        self.assertEqual(self.raw[122:128], self.code[123:128] + self.code[122:123])
        for r in self.guards:
            self.assertEqual((r['expected_relocations'], r['replacement_relocations']), ('-', '-'))
            self.assertEqual((r['insert_after'], r['omit']), ('', 'false'))

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms[self.symbol], self.entry)
        pos = elf_slot_offset(self.elf, self.entry, 980)
        self.assertEqual(self.elf[pos:pos+980], self.rom[self.rom_offset:self.rom_offset+980])
        data, refs = payload(C/f'build/src/game/{self.owner}.c.o', self.symbol)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 15)
        pos = elf_slot_offset(self.elf, TABLE + self.index * 4, 4)
        self.assertEqual(struct.unpack_from('>I', self.elf, pos)[0], self.entry)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22E8DC + self.index * 4)[0], self.entry)
        # Check the dispatcher slot lookup and sign extension against both images.
        call = elf_slot_offset(self.elf, 0x1513DC04, 40)
        self.assertEqual(self.elf[call:call+40], self.rom[0x16B0B4:0x16B0DC])
        self.assertEqual(struct.unpack_from('>10I', self.rom, 0x16B0B4),
                         (0x920D0073, 0x3C198009, 0x00062C00, 0x000D6080, 0x032CC821,
                          0x8F399E1C, 0x00055C03, 0x01602825, 0x0320F809, 0x02002025))

        limit = elf_slot_offset(self.elf, 0x800A7B60, 8)
        self.assertEqual(self.elf[limit:limit+8], struct.pack('>II', LIMIT, SCALE))
        self.assertEqual(self.rom[0x24C620:0x24C628], struct.pack('>II', LIMIT, SCALE))

    def test_paths(self):
        for words in (self.raw, self.code):
            visited = set()
            for case in CASES:
                for mode in range(4):
                    for view in (range(4) if mode else (-32768, -1, 0, 32767)):
                        for phase in (0, 8):
                            direct = check(words, case, view, mode, phase)
                            check(words, case, view, mode, phase, self.caller)
                            visited.update(direct.visits)
            # Word 109 is unreachable between two unconditional branch paths.
            self.assertEqual({ENTRY + 4*i for i in range(245)} - visited, {ENTRY + 4*109})

    def test_native(self):
        rows = []
        for case in CASES:
            width, height, start, end, basis, scale, tilt = case
            for mode in range(4):
                view = mode if mode else -1
                model = self.run_case(case, view, mode)
                values = [bits(v) for v in (width, height, *start, *end, *basis, scale, tilt)]
                coords = [model.get(BUFFER+16*i+2*j, 2) for i in range(4) for j in range(4)]
                rows.append((view, mode, values, model.trig, coords))
        source = '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'
        source += self.fragment+"""
static const struct Row {
    s16 view;
    int mode;
    u32 inputs[12], trig[3];
    u16 coords[16];
} rows[] = """+array(rows)+""";
static const struct Row *row;
static u8 actor[384] __attribute__((aligned(8)));
static Vtx vertices[8], other[8];
f32 D_800DD1E8[4], D_800DD1D8[4], D_800BE9A8, D_800A7B60, D_800A7B64;
static int stage, failed, calls;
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
static f32 trig(u8 phase, int index) {
    if(!row->mode || ++calls!=index || phase!=row->trig[0] || stage!=(row->mode>=2?3:1))
        failed=3;
    if(index==2 && row->mode==3) {
        D_800DD1E8[row->view]=-.25f;
        D_800DD1D8[row->view]=.75f;
    }
    return number(row->trig[index]);
}
f32 func_15048A40(u8 v) { return trig(v,1); }
f32 func_150489B0(u8 v) { return trig(v,2); }
static int run(void) {
    for(row=rows;row<rows+sizeof(rows)/sizeof(*rows);row++) {
        stage=failed=calls=0;
        for(int i=0;i<128;i++) ((u8 *)vertices)[i]=((u8 *)other)[i]=0xAD;
        for(int i=0;i<64;i++) actor[192+i]=i+1;
        for(int i=0;i<8;i++) ((f32 *)(actor+44))[i]=number(row->inputs[i]);
        if(row->mode){
            D_800DD1E8[row->view]=number(row->inputs[8]);
            D_800DD1D8[row->view]=number(row->inputs[9]);
            D_800BE9A8=number(row->inputs[10]);
            *(f32 *)(actor+352)=number(row->inputs[11]);
            D_800A7B60=number(0x3FC90FDB);
            D_800A7B64=number(0x4222F983);
        }
        Vtx *result=CALLBACK(actor,row->view);
        if(failed || calls!=(row->mode?2:0) || stage!=(row->mode>=2?3:1) || result!=(row->mode?vertices:NULL)) return 1;
        for(int i=0;i<128;i++) {
            u8 main=0xAD, alternate=0xAD;
            if(row->mode>=2 && i<64) main=i+1;
            if(i>=64 && row->mode==2) main=i-63;
            if(i>=64 && row->mode==3) alternate=i==64?99:i-63;
            if(i<64 && i%16<6 && row->mode) main=row->coords[(i/16)*4+(i%16)/2]>>(8*(i%2));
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
