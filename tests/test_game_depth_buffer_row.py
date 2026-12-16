"""Depth-buffer row commands and their caller's two actor flags."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode

ENTRY, WINDOW, END = 0x1512E5F0, 0x1510BE04, 0x1510BEAC
COLOR, VIEW = 0x1501A680, 0x1501A490
WIDTH, HEIGHT, DEPTH, SELECT = 0x800BE620, 0x800BE624, 0x800BE9C4, 0x80082FA6
ACTOR, BUFFER = 0x30000, 0x50000
MASK = 0xFFFFFFFF


class DepthMachine(FactoryOracle):
    def record_call(self, target):
        count = {ENTRY: 2, COLOR: 1, VIEW: 6}[target]
        args = tuple(x & MASK for x in self.arguments(count))
        self.calls.append((target, args))

    def hook(self, target):
        assert target in (COLOR, VIEW)
        result = self.calls[-1][1][0]+(8 if target == COLOR else 16)
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.r[2] = result
        self.f[:20] = [0xA6000000+i for i in range(20)]


class DepthRowTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, size):
            start = elf_slot_offset(elf, addr, size)
            raw = elf[start:start+size]
            if raw != rom[off:off+size]:
                raise AssertionError(hex(addr))
            return raw

        cls.body = struct.unpack('>188I', original(ENTRY, 0x15BAA0, 752))
        cls.color = struct.unpack('>19I', original(COLOR, 0x47B30, 76))
        cls.view = struct.unpack('>124I', original(VIEW, 0x47940, 496))
        cls.window = struct.unpack('>15I', original(WINDOW, 0x1392B4, 60))

    def check(self, width, row, link, view, enabled=1, flags=8):
        mem = {STACK+i: (i*17+0xA3) & 255 for i in range(-512, 64)}
        mem.update({BUFFER+i: (i*7) & 255 for i in range(-8, 176)})
        put(mem, ACTOR+0x8BA, row, 2)
        put(mem, ACTOR+0x8BC, 0x803A0050)
        mem[ACTOR+0x8B8] = enabled
        put(mem, ACTOR+0x84, flags)
        put(mem, WIDTH, width)
        put(mem, HEIGHT, 240)
        put(mem, SELECT, view & 65535, 2)
        put(mem, DEPTH, 0x801F1000)
        put(mem, 0x8002AAEC, 0x80200000)
        mem[0x800BE9C0] = 1
        want = dict(mem)
        code = {COLOR+4*i: w for i, w in enumerate(self.color)}
        if view == 255:
            code.update({VIEW+4*i: w for i, w in enumerate(self.view)})
        if link:
            code.update({ENTRY+4*i: w for i, w in enumerate(self.body)})
            code[END] = 0
        vm = DepthMachine(self.window if link else self.body, mem,
                          entry=WINDOW if link else ENTRY, connected=code, arguments=(BUFFER, ACTOR))
        if link:
            vm.r[16] = BUFFER
            vm.code = WindowCode(vm.code, vm)
            vm.code.ends = (END,)
            with self.assertRaises(WindowBoundary):
                vm.run()
        else:
            vm.run()
        self.assertEqual(vm.r[29], STACK)
        if link and not (enabled and flags & 8):
            self.assertEqual(vm.calls, [])
            self.assertEqual(vm.r[16], BUFFER)
            self.assertEqual(public(vm.memory), public(want))
            return
        calls = [(ENTRY, (BUFFER, ACTOR))] if link else []
        calls.extend([(COLOR, (BUFFER+120,)), (VIEW, (BUFFER+128, view & MASK, 0, 0, 0, 0))])
        self.assertEqual(vm.calls, calls)
        words = max(1, width//4)
        sync = (0xE7000000, 0)
        rect = ((width*4 & 0xFFF) << 12) | 4
        image = 0xFF100000 | ((width-1) & 0xFFF)
        expected = [
            sync, (0xEF202CFF, 0), (0xFD100000, (0x801F1000+row*width*2) & MASK),
            (0xF5100000, 0x07000000), (0xE6000000, 0),
            (0xF3000000, 0x07000000 | (min(width-1, 2047) << 12) | ((2047+words)//words)),
            sync, (0xF5100000 | (((width+3)//4 & 511) << 9), 0),
            (0xF2000000, (((width-1)*4) & 4095) << 12), (image, 0x803A0050),
            (0xED000000, rect), (0xE4000000 | rect, 0), (0xE1000000, 0),
            (0xF1000000, 0x10000400), sync, (image, 0x80200000),
            sync if view == 255 else None,
            (0xED008000, ((((width-2)*4) & 4095) << 12) | 960) if view == 255 else None,
            (0xEF082C3F, 0x00552230)]
        if link:
            expected.append(sync)
        for i, pair in enumerate(expected):
            if pair:
                put(want, BUFFER+8*i, pair[0])
                put(want, BUFFER+8*i+4, pair[1])
        self.assertEqual(vm.r[16 if link else 2], BUFFER+8*len(expected))
        self.assertEqual(data(vm.memory, BUFFER, 176), data(want, BUFFER, 176))
        self.assertEqual(public(vm.memory), public(want))

    def test_row(self):
        for width in (1, 3, 4, 5, 292, 320, 640, 2048, 2049, 4096):
            for row in (0, 1, 239, 65535):
                for view in (-1, 2, 255):
                    if width >= 4 or view != 255:
                        self.check(width, row, False, view)

    def test_caller(self):
        for enabled in (0, 1, 255):
            for flags in (0, 8, 9, 0xFFFFFFF7):
                for view in (2, 255):
                    self.check(320, 239, True, view, enabled, flags)

    def test_native(self):
        self.fixture = (self.conker/'src/game/generated_15BAA0.c').read_text() + DRIVER
        self.run_host(CASES)


DRIVER = r'''
s32 D_800BE620, D_800BE9C4;
s16 D_80082FA6;
static Gfx out[21];
static struct { u8 pad[0x8BA]; u16 row; u32 destination; } actor;
static int step, error;

Gfx *func_1501A680(Gfx *p) {
    if (step++ || p!=out+16) error=11;
    return p+1;
}

s32 func_1501A490(Gfx *p, s16 view, s32 a, s32 b, s32 c, s32 d) {
    if (step++!=1 || p!=out+17 || view!=D_80082FA6 || a || b || c || d) error=12;
    return (s32)(p+2);
}
'''

CASES = r'''
static int widths[]={1,3,4,5,292,320,640,2048,2049,4096};
int i,j,k;
D_800BE9C4=(s32)0x801F1000U;
actor.destination=0x803A0050U;
for (i=0;i<10;i++) for (j=0;j<4;j++) {
    int w=widths[i], n=w<4 ? 1 : w/4;
    u32 rect=((w*4 & 4095)<<12) | 4;
    D_800BE620=w;
    D_80082FA6=j==0 ? -1 : 255;
    actor.row=j==3 ? 65535 : j*123;
    u32 expected[][2]={
        {0xE7000000,0},{0xEF202CFF,0},{0xFD100000,0x801F1000U+2*w*actor.row},
        {0xF5100000,0x07000000},{0xE6000000,0},
        {0xF3000000,0x07000000|((w>2048?2047:w-1)<<12)|((2047+n)/n)},
        {0xE7000000,0},{0xF5100000|((((w+3)/4)&511)<<9),0},
        {0xF2000000,(((w-1)*4)&4095)<<12},{0xFF100000|(w-1),actor.destination},
        {0xED000000,rect},{0xE4000000|rect,0},{0xE1000000,0},
        {0xF1000000,0x10000400},{0xE7000000,0}
    };
    step=error=0;
    for(k=0;k<21;k++) out[k].words.w0=out[k].words.w1=0xABCDEF01;
    if (func_1512E5F0(out+1,(u8 *)&actor)!=out+20 || step!=2) return 10;
    if (error) return error;
    for(k=0;k<15;k++) {
        if(out[k+1].words.w0!=expected[k][0] || out[k+1].words.w1!=expected[k][1]) return 20+k;
    }
    if(out[19].words.w0!=0xEF082C3F || out[19].words.w1!=0x00552230) return 13;
    for(k=0;k<21;k++) {
        if(k==0 || (k>=16 && k<=18) || k==20) {
            if(out[k].words.w0!=0xABCDEF01 || out[k].words.w1!=0xABCDEF01) return 14;
        }
    }
}
'''
