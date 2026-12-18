"""Check projected texture strips through actor dispatch slot 24."""
import math
import subprocess
import tempfile
import unittest
from pathlib import Path
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
import struct
from tools.tests.test_game_endpoint_quad import (
    EndpointGuest, WindowBoundary, STACK, single, bits, ACTOR, BUFFER, OTHER, CAMERA, ALLOC, COPY,
)
from tools.tests.test_game_interpolated_quad import CASES, VIEW, PROJECT, QuadGuest

ENTRY = 0x151C7E98


class StripGuest(EndpointGuest):
    def record_call(self, target):
        if target == ENTRY:
            assert self.r[4:6] == [ACTOR, self.view]
        QuadGuest.record_call(self, target)

    def hook(self, target):
        if target != PROJECT:
            return super().hook(target)
        a, b, c, d = self.r[4:8]
        assert a == ACTOR + 52 and c == CAMERA and self.get(self.r[29] + 16, 4) == 0
        for i in range(3):
            assert self.get(b + 4*i, 4) == bits(self.direction[i])
            self.put(d + 4*i, bits(self.point[i]), 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBABE0000 + i
        self.f[:20] = [0xABCD0000 + i for i in range(20)]


def expected(case, mode, tex):
    width, _, start, end, camera, point = case
    main, other = (bytearray([173] * 128) for _ in range(2))
    if mode >= 2:
        main[:64] = bytes(range(1, 65))
        if mode == 2:
            main[64:] = main[:64]
        else:
            other[64:] = bytes([99, *range(2, 65)])
    if mode:
        delta = [single(single(b) - single(a)) for a, b in zip(start, end)]
        ray = [single(single(b) - single(a)) for a, b in zip(camera, point)]
        cross = [single(single(delta[i]*ray[j]) - single(delta[j]*ray[i]))
                 for i, j in ((1, 2), (2, 0), (0, 1))]
        x, y, z = (single(v*v) for v in cross)
        length = single(math.sqrt(single(single(x+y)+z)))
        scale = single(width/length) if length else 0
        for k, (pos, u) in enumerate(((end, 0), (start, 1), (start, 1), (end, 0))):
            sign = -1 if k < 2 else 1
            xyz = [int(single(single(v) + sign*single(w*scale))) for v, w in zip(pos, cross)]
            struct.pack_into(">5h", main, k*16, *xyz, 0, int(tex[u]))
    return main, other


def check(words, i, caller):
    view, mode, gate = i % 4, i // 4 % 4, i // 16
    case = CASES[(i // 4 + view) % len(CASES)]
    width, _, start, end, camera, point = case
    flags = (0, 4, 6, 6, 6, 6, 2, 2)[gate]
    masks = ((1 << view if gate in (3, 5) else 1 << (view+1)),
             (1 << view if gate in (4, 5) else 1 << (view+1)))
    phase = 8*(i % 2)
    vm = StripGuest(words, (0, width, start, end, camera), view, mode, phase, caller,
                    entry=ENTRY, index=24)
    vm.memory.update(dict.fromkeys(range(ACTOR+288, ACTOR+420), 173))
    vm.direction = [single(single(b)-single(a)) for a, b in zip(start, end)]
    vm.point = point
    tex = (i + .75, -i - 1.5)
    for j, v in enumerate(camera):
        vm.put(CAMERA + 4*j, bits(v), 4)
    vm.put(ACTOR + 406, flags, 1)
    for j, mask in enumerate(masks):
        vm.put(ACTOR + 412 + 4*j, CAMERA + 64 + 8*j, 4)
        vm.put(CAMERA + 66 + 8*j, mask, 2)
        vm.put(ACTOR + 272 + 4*j, bits(tex[j]), 4)
    vm.events.clear()
    try:
        vm.run()
    except WindowBoundary:
        assert caller and vm.r[16] == ACTOR and vm.r[29] == STACK + phase
        assert vm.f[20:] == vm.saved_f
    else:
        assert not caller
    active = gate >= 3
    calls = [ENTRY] if caller else []
    if active:
        calls += [ALLOC] + ([COPY]*2 if mode >= 2 else []) + ([VIEW, PROJECT] if mode else [])
    assert vm.calls == calls
    assert vm.r[2] == (BUFFER if active and mode else 0)
    for addr, data in zip((BUFFER, OTHER), expected(case, mode if active else 0, tex)):
        actual = bytes(vm.get(addr+j, 1) for j in range(128))
        assert actual == data, (i, actual.hex(), data.hex())
    return vm


ROOT = Path(__file__).resolve().parents[2]


class TextureStripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for address, offset, size in ((ENTRY, 0x1F5348, 1080), (0x80089E7C, 0x22E93C, 4),
                                      (0x1513DC04, 0x16B0B4, 40)):
            start = elf_slot_offset(elf, address, size)
            assert elf[start:start+size] == rom[offset:offset+size]
        assert struct.unpack_from(">I", rom, 0x22E93C)[0] == ENTRY
        cls.words = struct.unpack_from(">270I", rom, 0x1F5348)
        cls.caller = struct.unpack_from(">10I", rom, 0x16B0B4)
        src = (c / "src/game/generated_1F4650.c").read_text()
        start = src.index("Vtx *func_151C7E98(")
        cls.fragment = src[start:src.index("\n}", start)+2]

    def test_dispatch(self):
        visited = set()
        for i in range(128):
            vm = check(self.words, i, self.caller)
            visited.update(vm.visits)
        # The taken branch loads the flag in its delay slot. The other path returns.
        self.assertEqual(self.words[10:15], (0x57200004, 0x91090086, 0x100000FC, 0x00001025, 0x91090086))
        self.assertEqual(set(range(ENTRY, ENTRY+1080, 4)) - visited, {ENTRY+56})

    def test_native(self):
        rows = []
        for i in range(128):
            vm = check(self.words, i, None)
            values = [vm.get(ACTOR+j, 4) for j in range(44, 76, 4)]
            values += [vm.get(CAMERA+j, 4) for j in (0, 4, 8)]
            values += [bits(x) for x in vm.point]
            values += [vm.get(ACTOR+j, 4) for j in (272, 276)]
            coords = [vm.get(BUFFER+16*k+2*j, 2) for k in range(4) for j in range(5)]
            rows.append((vm.view, vm.mode, int(i >= 48), vm.get(ACTOR+406, 1),
                         vm.get(CAMERA+66, 2), vm.get(CAMERA+74, 2), values, coords))
        source = '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'
        source += 'void func_151D5D60(void *, s16, s32, Vtx **, u8 *);\n'
        source += 'f32 sqrtf(f32); f32 *func_15144B34(s32);\n'
        source += 'void func_15145548(struct17 *, struct17 *, struct17 *, struct17 *, f32 *);\n'
        source += self.fragment+"""
static const struct Row {
    s16 view;
    int mode, active, flags, left, right;
    u32 inputs[16];
    u16 coords[20];
} rows[] = """+array(rows)+""";
static const struct Row *row;
static u8 actor[424] __attribute__((aligned(8)));
static Vtx vertices[8], other[8];
static f32 camera[3];
static s16 masks[2][2];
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
f32 *func_15144B34(s32 view) {
    if(view!=row->view || stage!=(row->mode>=2?3:1)) failed=1;
    stage=4;
    return camera;
}
void func_15145548(struct17 *a,struct17 *b,struct17 *c,struct17 *d,f32 *e) {
    if(stage!=4 || a!=(struct17 *)(actor+52) || c!=(struct17 *)camera || e) failed=1;
    stage=5;
    for(int j=0;j<3;j++){
        if(((f32 *)b)[j]!=number(row->inputs[5+j])-number(row->inputs[2+j])) failed=1;
        ((f32 *)d)[j]=number(row->inputs[11+j]);
    }
}
static int run(void) {
    for(row=rows;row<rows+sizeof(rows)/sizeof(*rows);row++) {
        stage=failed=0;
        for(int i=0;i<128;i++) ((u8 *)vertices)[i]=((u8 *)other)[i]=0xAD;
        for(int i=0;i<64;i++) actor[192+i]=i+1;
        for(int i=0;i<8;i++) ((f32 *)(actor+44))[i]=number(row->inputs[i]);
        for(int j=0;j<3;j++) camera[j]=number(row->inputs[8+j]);
        actor[406]=row->flags;
        masks[0][1]=row->left;
        masks[1][1]=row->right;
        for(int j=0;j<2;j++){
            ((f32 *)(actor+272))[j]=number(row->inputs[14+j]);
            ((s16 **)(actor+412))[j]=masks[j];
        }
        Vtx *result=func_151C7E98(actor,row->view);
        if(failed || stage!=(row->active?(row->mode?5:1):0) ||
           result!=(row->active && row->mode?vertices:NULL)) return 1;
        if(!row->active && stage) return 1;
        for(int i=0;i<128;i++) {
            u8 main=0xAD, alternate=0xAD;
            if(row->active && row->mode>=2 && i<64) main=i+1;
            if(row->active && i>=64 && row->mode==2) main=i-63;
            if(row->active && i>=64 && row->mode==3) alternate=i==64?99:i-63;
            if(row->active && i<64 && i%16<10 && row->mode) main=row->coords[(i/16)*5+(i%16)/2]>>(8*(i%2));
            if(((u8 *)vertices)[i]!=main || ((u8 *)other)[i]!=alternate) return 2;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'quad.c', Path(temp)/'quad'
            src.write_text(source + START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-fno-strict-aliasing', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
