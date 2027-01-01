"""Exercise the view-indexed interpolated quad against the original US code."""
import csv
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, ALLOC, COPY, VIEW, PROJECT = 0x1519C56C, 0x151D5D60, 0x10022EC0, 0x15144B34, 0x15145548
ACTOR, CAMERA, BUFFER, OTHER = 0x110000, 0x120000, 0x130000, 0x140000
# Half width, interpolation, start, end, camera and projected point.
CASES = (
    (3., .5, (1., 2., 3.), (11., 2., 3.), (3., 6., 3.), (3., 2., 3.)),
    (4., 0., (-1., 2., 3.), (4., 6., 0.), (2., 1., 0.), (-1., 2., 3.)),
    (2., 1., (4., 1., -6.), (8., 1., -6.), (9., 1., -6.), (8., 1., -6.)),
    (-5.5, 1.5, (-7., 1.5, 2.), (5., 3., -9.), (-4., 1., 2.), (-7., 1.5, 2.)),
    (0., -1., (1., -3., 2.), (2., 3., 5.), (4., -4., 7.), (1., -3., 2.)),
    (12.25, .3, (-15.9, 3.1, 0.), (37., 6., -5.), (4., 3., 8.), (0., 3., 0.)),
)


class QuadGuest(CameraRibbonOracle):
    def __init__(self, words, case, view, mode, phase=0):
        memory = {}
        for address, size in ((STACK-144, 168), (ACTOR, 288), (CAMERA, 12),
                              (BUFFER, 128), (OTHER, 128)):
            memory.update(dict.fromkeys(range(address, address+size), 0xAD))
        super().__init__(words, memory, phase=phase, entry=ENTRY, args=(ACTOR, view))
        width, scale, start, end, camera, self.point = case
        self.view, self.mode = view, mode
        for base, values in ((ACTOR+44, (width, scale, *start, *end)), (CAMERA, camera)):
            for i, value in enumerate(values):
                self.put(base+4*i, bits(value), 4)
        for i in range(64):
            self.put(ACTOR+192+i, i+1, 1)
        self.events.clear()

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        a, b, c, d = self.r[4:8]
        result = 0
        if target == ALLOC:
            assert (a, b, c) == (ACTOR+256, self.view & 0xFFFFFFFF, 64)
            self.put(d, BUFFER if self.mode else 0, 4)
            self.put(self.get(self.r[29]+16, 4), int(self.mode >= 2), 1)
            if self.mode:
                self.put(a+4*self.view, BUFFER, 4)
        elif target == COPY:
            second = self.calls.count(COPY) == 2
            dest = (OTHER if self.mode == 3 else BUFFER)+64 if second else BUFFER
            assert (a, b, c) == (dest, ACTOR+192, 64)
            for i in range(64):
                self.put(a+i, self.get(b+i, 1), 1)
            if not second and self.mode == 3:
                self.put(ACTOR+256+4*self.view, OTHER, 4)
                self.put(ACTOR+192, 99, 1)
            result = a
        elif target == VIEW:
            assert a == self.view
            result = CAMERA
        else:
            assert target == PROJECT and a == ACTOR+52 and c == CAMERA
            self.delta = tuple(self.get(b+4*i, 4) for i in range(3))
            for i, value in enumerate(self.point):
                self.put(d+4*i, bits(value), 4)
            self.put(self.get(self.r[29]+16, 4), bits(.25), 4)
            if self.mode == 3:
                self.put(ACTOR+52, bits(20.25), 4)
                self.put(CAMERA+4, bits(-3.5), 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBABE0000+i
        self.f[:20] = [0xABCD0000+i for i in range(20)]
        self.r[2] = result


class InterpolatedQuadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from('>233I', cls.rom, 0x1C9A1C))
        source = (C/'src/game/generated_1C2C60.c').read_text()
        pos = source.index('Vtx *func_1519C56C(')
        cls.fragment = source[source.rindex('void func_151D5D60(', 0, pos):source.index('\n}', pos)+2]
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1519C56C']
        assert not rows, "The interpolated quad must compile without guards"
        obj = 'build/src/game/generated_1C2C60.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=C, text=True)
        command = next(shlex.split(line) for line in plan.splitlines()
                       if f' -o {obj}.compact ' in line)
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder) / 'quad.o'
            subprocess.run([*command[:-2], raw, command[-1]], cwd=C, check=True)
            data, refs = payload(raw, 'func_1519C56C')
        assert (data, refs) == payload(C / obj, 'func_1519C56C')
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.raw = bound_blob(data, refs, symbols)
        assert cls.raw == cls.code

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms['func_1519C56C'], ENTRY)
        pos = elf_slot_offset(self.elf, ENTRY, 932)
        self.assertEqual(self.elf[pos:pos+932], self.rom[0x1C9A1C:0x1C9DC0])
        data, refs = payload(C/'build/src/game/generated_1C2C60.c.o', 'func_1519C56C')
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 5)
        pos = elf_slot_offset(self.elf, 0x80089E1C+26*4, 4)
        self.assertEqual(struct.unpack_from('>I', self.elf, pos)[0], ENTRY)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22E944)[0], ENTRY)
        # Check the dispatcher slot lookup and sign extension against both images.
        call = elf_slot_offset(self.elf, 0x1513DC04, 40)
        self.assertEqual(self.elf[call:call+40], self.rom[0x16B0B4:0x16B0DC])
        self.assertEqual(struct.unpack_from('>10I', self.rom, 0x16B0B4),
                         (0x920D0073, 0x3C198009, 0x00062C00, 0x000D6080, 0x032CC821,
                          0x8F399E1C, 0x00055C03, 0x01602825, 0x0320F809, 0x02002025))

    def compare(self, case, view, mode):
        first, second = [QuadGuest(w, case, view, mode, phase).run()
                         for w, phase in ((self.raw, 0), (self.code, 8))]
        calls = [ALLOC]+([COPY]*2 if mode >= 2 else [])+([VIEW, PROJECT] if mode else [])
        for model in (first, second):
            self.assertEqual(model.calls, calls)
            self.assertEqual(model.r[2], BUFFER if mode else 0)
        self.assertEqual([e for e in first.events if e[1] >= ACTOR],
                         [e for e in second.events if e[1] >= ACTOR])
        return second

    def test_paths(self):
        for view in (-32768, -1, 0, 32767):
            self.compare(CASES[0], view, 0)
        visited = set()
        for case in CASES:
            for mode in (1, 2, 3):
                visited.update(self.compare(case, mode, mode).visits)
        visited.update(self.compare(CASES[0], 0, 0).visits)
        self.assertEqual(len(visited), len(self.code))

    def test_native(self):
        rows = []
        for case in CASES:
            width, scale, start, end, camera, point = case
            for mode in range(4):
                view = mode if mode else -1
                model = self.compare(case, view, mode)
                values = [bits(v) for v in (width, scale, *start, *end, *camera, *point)]
                coords = [model.get(BUFFER+16*i+2*j, 2) for i in range(4) for j in range(4)]
                rows.append((view, mode, values, getattr(model, 'delta', (0, 0, 0)), coords))
        source = '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'
        source += self.fragment+"""
static const struct Row {
    s16 view;
    int mode;
    u32 inputs[14], delta[3];
    u16 coords[16];
} rows[] = """+array(rows)+""";
static const struct Row *row;
static u8 actor[288] __attribute__((aligned(8)));
static Vtx vertices[8], other[8];
static f32 camera[3];
static int stage, failed;
static f32 number(u32 v) { union {u32 u; f32 f;} x={v}; return x.f; }
static u32 raw(f32 f) { union {f32 f; u32 u;} x={f}; return x.u; }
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
f32 *func_15144B34(s32 view) {
    if(stage!=(row->mode>=2?3:1) || view!=row->view) failed=3;
    stage=4;
    return camera;
}
void func_15145548(struct17 *a,struct17 *b,struct17 *c,struct17 *d,f32 *parameter) {
    if(stage++!=4 || (u8 *)a!=actor+52 || (void *)c!=camera || !parameter ||
       raw(b->unk0)!=row->delta[0] || raw(b->unk4)!=row->delta[1] || raw(b->unk8)!=row->delta[2])
        failed=4;
    d->unk0=number(row->inputs[11]); d->unk4=number(row->inputs[12]); d->unk8=number(row->inputs[13]);
    *parameter=.25f;
    if(row->mode==3) { *(f32 *)(actor+52)=20.25f; camera[1]=-3.5f; }
}
static int run(void) {
    for(row=rows;row<rows+sizeof(rows)/sizeof(*rows);row++) {
        stage=failed=0;
        for(int i=0;i<128;i++) ((u8 *)vertices)[i]=((u8 *)other)[i]=0xAD;
        for(int i=0;i<64;i++) actor[192+i]=i+1;
        for(int i=0;i<8;i++) ((f32 *)(actor+44))[i]=number(row->inputs[i]);
        for(int i=0;i<3;i++) camera[i]=number(row->inputs[8+i]);
        Vtx *result=func_1519C56C(actor,row->view);
        if(failed || stage!=(row->mode?5:1) || result!=(row->mode?vertices:NULL)) return 1;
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
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                             'native interpolated quad fixture failed')
