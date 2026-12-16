"""Check the view-indexed ribbon builder against retail and a geometric model."""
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
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, ALLOC, COPY = 0x150E63A0, 0x151D5D60, 0x10022EC0
ACTOR, VIEWS, BUFFER, OTHER = 0x110000, 0x120000, 0x130000, 0x140000
# Half width, length, position, direction, eye, opacity.
SHAPES = [
    # Midpoint rounding breaks collinearity at a single-precision boundary.
    (3, 1/1024, (16384, 16384, 0), (1, 2, 0), (16384, 16384, 0), 99),
    (3, 2, (1, 2, 3), (1, 0, 0), (0, 5, 3), 255),
    (3, 2, (1, 2, 3), (1, 0, 0), (0, -5, 3), 0),
    (4, 0, (5, -6, 7), (4, 5, 6), (8, 9, 10), 128),
    (2, 1, (4, 1, -6), (0, 0, 0), (9, 1, -6), 1),
    (7, 2, (-4, 1, 2), (1, 0, 0), (99, 1, 2), 7),
    (-5.5, 1.5, (-7, 1.5, 2), (5, 3, -9), (-4, 1, 2), 63),
    (0, -1, (1, -3, 2), (2, 3, 5), (4, -4, 7), 191),
    (12.25, .3, (-15.9, 3.1, 0), (37, 6, -5), (4, 3, 8), 207),
]
# Modes cover allocation failure, cached vertices, fresh storage and a pointer
# changed by the first copy. The returned cursor can address either half.
CASES = [(SHAPES[0], v, 0, 0) for v in (-32768, -1, 0, 32767)]
CASES += [(shape, v, mode, half) for shape in SHAPES for v in range(4)
          for mode in (1, 2, 3) for half in (0, 64)]


def single(x):
    return floating(bits(x))


def expected(case, order):
    shape, view, mode, half = case
    width, length, start, direction, eye, alpha = shape
    main, other = bytearray([0xad]*128), bytearray([0xad]*128)
    if not mode:
        return main, other
    if mode >= 2:
        main[:64] = bytes(range(1, 65))
        if mode == 3:
            other[64:] = bytes([99, *range(2, 65)])
        else:
            main[64:] = main[:64]
    start = list(map(single, start))
    end = [single(x-single(single(length)*d)) for x, d in zip(start, direction)]
    delta = [single(b-a) for a, b in zip(start, end)]
    ray = [single(single(a+d*.5)-e) for a, d, e in zip(start, delta, eye)]
    cross = [single(single(delta[i]*ray[j])-single(delta[j]*ray[i]))
             for i, j in ((1, 2), (2, 0), (0, 1))]
    x, y, z = [single(t*t) for t in cross]
    norm = single(math.sqrt(single(single(x+y)+z)))
    side = [single(t*single(width/norm)) if norm else 0 for t in cross]
    for i, center in enumerate((start, end, end, start)):
        sign = -1 if i < 2 else 1
        coords = [int(single(a+sign*b)) for a, b in zip(center, side)]
        struct.pack_into(order+'hhhH', main, half+16*i, *coords, 0)
        main[half+16*i+15] = alpha if i in (0, 3) else 0
    return main, other


class RibbonGuest(CameraRibbonOracle):
    def __init__(self, words, case, phase):
        shape, self.view, self.buffer_mode, self.half = case
        width, length, start, direction, eye, alpha = shape
        memory = {}
        for base, size in ((STACK-192, 256), (ACTOR, 288), (BUFFER, 128), (OTHER, 128)):
            memory.update(dict.fromkeys(range(base-8, base+size+8), 0xad))
        if self.buffer_mode:
            eye_base = VIEWS+self.view*0x9a0+0x2f8
            memory.update(dict.fromkeys(range(eye_base, eye_base+12), 0))
            memory.update(dict.fromkeys(range(0x800DBFF0, 0x800DBFF4), 0))
        super().__init__(words, memory, phase=phase, entry=ENTRY, args=(ACTOR, self.view))
        for i, v in enumerate((width, length, *start, *direction)):
            self.put(ACTOR+44+4*i, bits(v), 4)
        self.put(ACTOR+92, alpha, 1)
        if self.buffer_mode:
            self.put(0x800DBFF0, VIEWS, 4)
            for i, v in enumerate(eye):
                self.put(VIEWS+self.view*0x9a0+0x2f8+4*i, bits(v), 4)
        for i in range(64):
            self.put(ACTOR+192+i, i+1, 1)
        self.events.clear()

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        a, b, c, d = self.r[4:8]
        result = 0
        if target == ALLOC:
            assert (a, b, c) == (ACTOR+256, self.view & 0xffffffff, 64)
            self.put(d, BUFFER+self.half if self.buffer_mode else 0, 4)
            self.put(self.get(self.r[29]+16, 4), int(self.buffer_mode >= 2), 1)
            if self.buffer_mode:
                self.put(a+4*self.view, BUFFER, 4)
        else:
            assert target == COPY
            second = self.calls.count(COPY) == 2
            dest = (OTHER if self.buffer_mode == 3 else BUFFER)+64 if second else BUFFER
            assert (a, b, c) == (dest, ACTOR+192, 64)
            for i in range(64):
                self.put(a+i, self.get(b+i, 1), 1)
            if not second and self.buffer_mode == 3:
                self.put(ACTOR+256+4*self.view, OTHER, 4)
                self.put(ACTOR+192, 99, 1)
            result = a
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xbabe0000+i
        self.f[:20] = [0xabcd0000+i for i in range(20)]
        self.r[2] = result


class RibbonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>255I', cls.rom, 0x113850))

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_150E63A0'], ENTRY)
        pos = elf_slot_offset(elf, 0x150E5FD0, 2272)
        self.assertEqual(elf[pos:pos+2272], self.rom[0x113480:0x113D60])
        data, refs = payload(C/'build/src/game/generated_113480.c.o', 'func_150E63A0')
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 5)
        pos = elf_slot_offset(elf, 0x80089E1C+15*4, 4)
        self.assertEqual(struct.unpack_from('>I', elf, pos)[0], ENTRY)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22E918)[0], ENTRY)
        call = elf_slot_offset(elf, 0x1513DC04, 40)
        self.assertEqual(elf[call:call+40], self.rom[0x16B0B4:0x16B0DC])
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_150E63A0' for r in csv.DictReader(ledger)))

    def test_paths(self):
        visited = set()
        for case in CASES:
            _, view, mode, half = case
            main, other = expected(case, '>')
            for phase in (0, 8):
                guest = RibbonGuest(self.code, case, phase)
                prior = guest.memory.copy()
                prior.update(enumerate(main, BUFFER))
                prior.update(enumerate(other, OTHER))
                if mode:
                    addr = OTHER if mode == 3 else BUFFER
                    prior.update(enumerate(struct.pack('>I', addr), ACTOR+256+view*4))
                if mode == 3:
                    prior[ACTOR+192] = 99
                guest.run()
                self.assertEqual(guest.r[2], BUFFER+half if mode else 0)
                self.assertEqual(guest.calls, [ALLOC]+[COPY]*int(mode >= 2)*2)
                self.assertEqual({a:v for a,v in guest.memory.items() if not STACK-192 <= a < STACK+32},
                                 {a:v for a,v in prior.items() if not STACK-192 <= a < STACK+32}, case)
                visited.update(guest.visits)
        self.assertEqual(len(visited), 255)

    def test_native(self):
        rows = []
        for case in CASES:
            shape, view, mode, half = case
            width, length, start, direction, eye, alpha = shape
            main, other = expected(case, '<')
            values = [bits(x) for x in (width, length, *start, *direction, *eye)]
            rows.append((view, mode, half, alpha, values, list(main), list(other)))
        owner = (C/'src/game/generated_113480.c').read_text()
        fragment = owner[owner.index('typedef struct { f32 x, y, z; } RibbonPoint113480;'):
                         owner.index('#undef RIBBON_ACTOR')+len('#undef RIBBON_ACTOR')]
        source = '#include <ultra64.h>\n#include <string.h>\n'+fragment+"""
static const struct Row {
    s16 view;
    int mode, half;
    u8 alpha;
    u32 inputs[11];
    u8 main[128], other[128];
} rows[] = """+array(rows)+""";
static const struct Row *row;
static RibbonActor113480 actor;
static RibbonView113480 cameras[4];
RibbonView113480 *D_800DBFF0;
static Vtx vertices[8], other[8];
static int stage, failed;

static f32 number(u32 v) { union {u32 u; f32 f;} x={v}; return x.f; }
f32 sqrtf(f32 v) { __asm__("sqrtss %1,%0" : "=x"(v) : "x"(v)); return v; }
void func_151D5D60(void *slots,s16 view,s32 size,Vtx **cursor,u8 *fresh) {
    if(stage++ || slots!=actor.buffers || view!=row->view || size!=64) failed=1;
    *cursor=row->mode ? vertices+row->half/16 : NULL;
    *fresh=row->mode>=2;
    if(row->mode) actor.buffers[row->view]=(u8 *)vertices;
}
void *memcpy(void *out,const void *in,size_t n) {
    u8 *dest=(u8 *)vertices;
    if(stage==2) dest=(u8 *)(row->mode==3?other:vertices)+64;
    if((stage!=1 && stage!=2) || row->mode<2 || out!=dest || in!=actor.vertexTemplate || n!=64) {
        failed=2;
        return out;
    }
    for(int i=0;i<64;i++) dest[i]=((const u8 *)in)[i];
    if(stage++==1 && row->mode==3) {
        actor.buffers[row->view]=(u8 *)other;
        ((u8 *)actor.vertexTemplate)[0]=99;
    }
    return out;
}
static RibbonPoint113480 point(const u32 *p) {
    return (RibbonPoint113480){number(p[0]),number(p[1]),number(p[2])};
}
static int run(void) {
    if(sizeof(RibbonView113480)!=0x9a0 || (u8 *)actor.buffers-(u8 *)&actor!=256) return 4;
    for(row=rows;row<rows+sizeof(rows)/sizeof(*rows);row++) {
        stage=failed=0;
        for(int i=0;i<128;i++) ((u8 *)vertices)[i]=((u8 *)other)[i]=0xad;
        for(int i=0;i<64;i++) ((u8 *)actor.vertexTemplate)[i]=i+1;
        actor.halfWidth=number(row->inputs[0]);
        actor.length=number(row->inputs[1]);
        actor.alpha=row->alpha;
        actor.position=point(row->inputs+2);
        actor.direction=point(row->inputs+5);
        D_800DBFF0=row->mode ? cameras : NULL;
        if(row->mode) cameras[row->view].eye=point(row->inputs+8);
        Vtx *result=func_150E63A0((u8 *)&actor,row->view);
        if(failed || stage!=(row->mode>=2?3:1)) return 1;
        if(result!=(row->mode ? vertices+row->half/16 : NULL)) return 2;
        for(int i=0;i<128;i++) {
            if(((u8 *)vertices)[i]!=row->main[i] || ((u8 *)other)[i]!=row->other[i]) return 3;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'ribbon.c', Path(temp)/'ribbon'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-fno-builtin', '-mstackrealign', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
