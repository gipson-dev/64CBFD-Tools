"""Exercise the inline quad renderer against the original US code."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

from tools.tests.test_game_quad_dispatcher import (
    ACTOR, OUTPUT, BLEND, TEXTURE, LIGHT, FIRST, SECOND, GEOM,
    TEX, ENV, PRIM, MODE, RENDER, COUNTS,
)

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY = 0x1513CBF0


class InlineGuest(CameraRibbonOracle):
    def __init__(self, words, view, path, texture, flags, phase):
        memory = {}
        for addr, size in ((STACK-128, 160), (ACTOR, 192), (OUTPUT, 96),
                           (BLEND+248, 8), (TEXTURE, 4)):
            memory.update(dict.fromkeys(range(addr, addr+size), 0xAD))
        super().__init__(words, memory, phase=phase, entry=ENTRY, args=(OUTPUT, ACTOR, view))
        self.path = path
        for offset, value, size in ((16, int(path != 0), 4), (30, texture, 1), (48, 0x35A41C1F, 4),
                                    (24, flags | (0x2000 if path != 2 else 0), 4),
                                    (56, 0 if path == 1 else 1 << view, 1)):
            self.put(ACTOR+offset, value, size)
        for addr, value in ((BLEND+248, 0x84000000), (BLEND+252, 0x1000), (TEXTURE, 0x40000000)):
            self.put(addr, value, 4)
        self.events.clear()

    def record_call(self, target):
        self.calls.append(target)
        self.arguments_by_call.append(tuple(self.arguments(COUNTS[target])))

    def hook(self, target):
        args = self.arguments_by_call[-1]
        result = 0
        if target in (FIRST, SECOND):
            for dest, value in zip(args, (-32768, 32767, -71, 27) if target == FIRST else (4, -9, 7, 6)):
                self.put(dest, value & 65535, 2)
        else:
            result = args[0]+8
            if target == MODE and self.path == 4:
                self.put(ACTOR+30, 255, 1)
            if target not in (LIGHT, GEOM):
                sync = args[9] if target == TEX else args[-1]
                self.get(sync, 1)
                self.put(sync, 0, 1)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBABE0000+i
        self.f[:20] = [0xABCD0000+i for i in range(20)]
        self.r[2] = result


class InlineQuadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from('>235I', cls.rom, 0x16A0A0))
        cls.syms = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        source = (C/'src/game_169510.c').read_text()
        pos = source.index('Gfx *func_1513CBF0(Gfx *output')
        start = source.rindex('typedef struct {', 0, source.index('} ViewDimensions169510;'))
        cls.fragment = source[start:source.index('\n}', pos)+2]
        data, refs = payload(C/'build/src/game_169510.c.o', 'func_1513CBF0')
        assert len(refs) == 15 and bound_blob(data, refs, cls.syms) == cls.code
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1513CBF0']
        assert len(rows) == 21
        raw = bytearray(data)
        for row in rows:
            i = int(row['offset'], 0)
            assert struct.unpack_from('>I', raw, i)[0] == int(row['replacement'], 0)
            struct.pack_into('>I', raw, i, int(row['expected'], 0))
            refs.pop(i, None)
            if row['expected_relocations'] != '-':
                refs[i] = [tuple(row['expected_relocations'].split(':'))]
        cls.raw = bound_blob(bytes(raw), refs, cls.syms)
        assert sum(a == b for a, b in zip(cls.raw, cls.code)) == 214

    def test_linked(self):
        self.assertEqual(self.syms['func_1513CBF0'], ENTRY)
        for addr, offset, size in ((ENTRY, 0x16A0A0, 940), (0x8008BA2C, 0x2304EC, 4),
                                   (0x8008C3B8, 0x230E78, 4)):
            pos = elf_slot_offset(self.elf, addr, size)
            self.assertEqual(self.elf[pos:pos+size], self.rom[offset:offset+size])
            if size == 4:
                self.assertEqual(struct.unpack_from('>I', self.elf, pos)[0], ENTRY)

    def test_paths(self):
        seen = set()
        for path in range(5):
            for view in range(4):
                for texture in (3, 255):
                    for extra in (0, 0x24700):
                        flags = (0x10*view) | extra
                        pair = [InlineGuest(words, view, path, texture, flags, phase).run()
                                for words, phase in ((self.raw, 0), (self.code, 8))]
                        seen.update(pair[1].visits)
                        calls = []
                        if path >= 2:
                            calls += [LIGHT, FIRST, SECOND, GEOM]
                            if texture != 255:
                                calls.append(TEX)
                            calls += [ENV, PRIM, MODE, RENDER]
                        for machine in pair:
                            self.assertEqual(machine.calls, calls)
                            end = OUTPUT if path < 2 else OUTPUT+72+8*(texture != 255)
                            self.assertEqual(machine.r[2], end)
                        adjusted = [tuple(x-8 if STACK-128 <= x < STACK+8 else x for x in args)
                                    for args in pair[1].arguments_by_call]
                        self.assertEqual(pair[0].arguments_by_call, adjusted)
                        self.assertEqual(*([e for e in m.events if e[1] >= ACTOR] for m in pair))
        # Duplicate default assignments following unconditional branches.
        self.assertEqual(set(range(235))-{(pc-ENTRY)//4 for pc in seen}, {59, 90, 132})

    def test_native(self):
        source = """
#include <ultra64.h>
#include "structs.h"
Gfx *func_1513F4E4(Gfx *, u8, u8 *);
""" + self.fragment + """
static u8 actor[288] __attribute__((aligned(8)));
static Gfx output[12];
static int path, view, calls, failed, cursor, tex;
static u32 flags;
static u8 *dirty;
static void check(int ok) { if(!ok) failed=1; }
static void advance(Gfx *p,int step) {
    check(p==output+cursor && calls==step);
    cursor++;
    calls++;
}
static void syncCheck(u8 *p) {
    if(!dirty) { dirty=p; check(*p==1); }
    else check(dirty==p && *p==0);
    *p=0;
}
ViewDimensions169510 D_80090B60[256];
u32 D_800D2C9C=0x40000000;
u32 D_800A4AC8[256][2]={[31]={0x80000000,0x1010}};
Gfx *func_151462C8(Gfx *p,void *d,u8 m,u8 *a,u8 s,s16 i,struct17 *pos,u8 f,s32 extra) {
    advance(p,0);
    check(d==actor+132 && !m && !a && !s && i==view && (void *)pos==actor+164 && f==2);
    check(extra==((flags&0x4000)?-77:0));
    return p+1;
}
#define COLOR_ARGS s16 *r,s16 *g,s16 *b,s16 *a,u8 i,u8 j,u8 k,u8 l,u8 x,u8 y,u8 z,u8 w,u8 h,u8 m
#define INPUTS (i==1 && j==2 && k==3 && l==4 && x==255 && y==255 && z==255 && w==7 && h==8)
void func_151441A4(COLOR_ARGS) {
    check(calls++==1 && INPUTS && m==((flags&0x100)?9:3));
    *r=-32768; *g=32767; *b=-71; *a=27;
}
void func_151442FC(COLOR_ARGS) {
    check(calls++==2 && INPUTS && m==((flags&0x200)?10:4));
    *r=4; *g=-9; *b=7; *a=6;
}
Gfx *func_15142B7C(Gfx *p,u32 a,u32 b) {
    advance(p,3);
    check(a==(1|((flags&0x30)<<5)|((flags&0x400)<<7)) && b==0x600);
    return p+1;
}
Gfx *func_15142E24(Gfx *p,void *s,s32 n,s32 width,s32 h,s32 v,s32 i,u8 k,u8 *a,u8 *d,s32 f) {
    advance(p,4);
    check(s==D_80090B60+3 && n==-33 && width==2);
    check(!h && !v && i==3 && !k && !a && f==((flags&0x20000)?62:3));
    syncCheck(d);
    return p+1;
}
Gfx *func_15142C10(Gfx *p,s32 r,s32 g,s32 b,s32 a,u8 *d) {
    advance(p,4+tex); syncCheck(d);
    check(r==4 && g==-9 && b==7 && a==6);
    return p+1;
}
Gfx *func_15142CF0(Gfx *p,s32 m,s32 l,s32 r,s32 g,s32 b,s32 a,u8 *d) {
    advance(p,5+tex); syncCheck(d);
    check(m==0 && !l && r==-32768 && g==32767 && b==-71 && a==27);
    return p+1;
}
Gfx *func_1513F4E4(Gfx *p,u8 m,u8 *d) {
    advance(p,6+tex); syncCheck(d); check(m==164);
    return p+1;
}
Gfx *func_15142FBC(Gfx *p,u32 a,u32 b,u8 *d) {
    advance(p,7+tex); syncCheck(d);
    check(a==(0x82CA0|(tex?0x40000000:0)) && b==0x80001010);
    return p+1;
}
static int run(void) {
    *(u32 *)(actor+48)=0x35A41C1F;
    *(s32 *)(actor+32)=-33;
    *(s32 *)(actor+52)=-77;
    for(int i=0;i<4;i++) actor[42+i]=i+1;
    actor[40]=7; actor[41]=8; actor[46]=9; actor[47]=10;
    for(path=0;path<4;path++) for(view=0;view<4;view++) for(tex=0;tex<2;tex++)
    for(int extra=0;extra<2;extra++) {
        cursor=calls=0; dirty=NULL;
        flags=(path==2?0:0x2000) | (view<<4) | (extra?0x24700:0);
        *(u32 *)(actor+16)=path!=0;
        actor[30]=tex?3:255;
        *(u32 *)(actor+24)=flags;
        actor[56]=path==1?0:1<<view;
        Gfx *end=func_1513CBF0(output,actor,view);
        if(path<2) {
            check(end==output && calls==0);
        } else {
            check(calls==8+tex && end==output+cursor+3);
            check(output[cursor].words.w0==0x01004008 && output[cursor].words.w1==(u32)(actor+64));
            check(output[cursor+1].words.w0==0x05000204 && output[cursor+1].words.w1==0);
            check(output[cursor+2].words.w0==0x05000406 && output[cursor+2].words.w1==0);
        }
        if(failed) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'quad.c', Path(temp)/'quad'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', '-Wno-unused-variable', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                             'native inline quad fixture failed')
