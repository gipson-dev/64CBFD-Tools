"""Check the player overlay's display list, cursor, size byte and fade calls."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating, signed
from tools.tests.test_game_look_at_match import MatrixGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN, ENTRY = 'func_1507DB6C', 0x1507DB6C
LOAD, RESET, FADE = 0x1510D0EC, 0x15181DC8, 0x1517EE40
MASK, SIZES, VIEW_BASE = 0x800D18A2, 0x800D18A4, 0x800BE628
CURSOR, VIEWS, TEXTURE = 0x200000, 0x300000, 0x80408000
SETUP = [0xDE000000, 0x80086B80, 0xFD180000, TEXTURE,
         0xF5180000, 0x07080200, 0xE6000000, 0, 0xF3000000, 0x073FF000,
         0xE7000000, 0, 0xF5181000, 0x80200, 0xF2000000, 0x7C07C,
         0xEF002C3F, 0x0F0A4004]


class OverlayGuest(MatrixGuest):
    def execute(self, w):
        op, rs, rt, rd, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w & 63
        if op == 10:
            self.r[rt] = int(signed(self.r[rs]) < (w & 65535))
        elif op == 0 and fn == 4:
            self.r[rd] = self.r[rt] << (self.r[rs] & 31) & 0xFFFFFFFF
        elif op == 0 and fn == 36:
            self.r[rd] = self.r[rs] & self.r[rt]
        elif op == 0 and fn == 39:
            self.r[rd] = ~(self.r[rs] | self.r[rt]) & 0xFFFFFFFF
        elif (op,rs,fn) == (17,16,13):
            self.f[w >> 6 & 31] = int(floating(self.f[rd])) & 0xFFFFFFFF
        else:
            super().execute(w)

    def call(self, target):
        self.events.append(target)
        sp = self.STACK - 40
        assert self.r[29] == sp
        if target == LOAD:
            assert self.r[4:8] == [0xD0F,0,3,0]
            assert self.packet(2) == SETUP[:2]
            self.put(MASK, self.mask, 2)
        else:
            assert self.packet(18) == SETUP
            assert self.get(MASK,2) == 0x5500
            if target == RESET:
                assert self.r[4] == self.player
            else:
                assert target == FADE and self.r[4:8] == [0,0,0,120]
                assert self.get(sp+16,4) == 0 and self.get(sp+20,4) == self.player
        for i in (*range(1,16), 24, 25):
            self.r[i] = 0xDEAD0000+i
        self.f[:20] = [0xDEADC0DE]*20
        if target == LOAD:
            self.r[2] = TEXTURE

    def packet(self, size):
        return [self.get(CURSOR+4*i,4) for i in range(size)]

    def simulate(self, words, player, shrink, size, edges):
        self.r[4:6] = [CURSOR,player]
        self.player = player
        self.mask = 0x5500 | (shrink << player)
        self.put(MASK, self.mask ^ (1 << player), 2)
        self.put(SIZES+player,size,1)
        self.put(VIEW_BASE,VIEWS,4)
        for i,x in enumerate(edges):
            self.put(VIEWS+384*player+36+4*i,bits(x),4)
        pc = 0
        for _ in range(190):
            w = words[pc]
            self.visits.add(pc)
            op = w >> 26
            if op in (4,5):
                take = (self.r[w >> 21 & 31] == self.r[w >> 16 & 31]) == (op == 4)
                self.visits.add(pc+1)
                self.execute(words[pc+1])
                pc += 1 + (w & 65535) if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(words[pc+1])
                if op != 3:
                    break
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('overlay did not return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        assert self.f[20:] == self.saved
        terminal = shrink and size < 4
        assert self.events == ([LOAD, RESET, FADE] if terminal else [LOAD])
        expected = SETUP.copy()
        updated = size
        writes = [(CURSOR+4*i,4) for i in range(18)]
        if terminal:
            writes.append((MASK,2))
        else:
            updated = size-4 if shrink else min((size+4) & 255, 60)
            writes.append((SIZES+player,1))
            if not shrink and ((size+4) & 255) > 60:
                writes.append((SIZES+player,1))
            top, bottom, left, right = edges
            x = int(floating(bits(right+left)))*2
            y = int(floating(bits(bottom+top)))*2
            radius = updated+4
            step = 65536//radius
            expected.extend([0xE4000000 | ((x+radius)&4095)<<12 | ((y+radius)&4095),
                             ((x-radius)&4095)<<12 | ((y-radius)&4095),
                             0xE1000000, 0, 0xF1000000, step*0x10001])
            writes.extend((CURSOR+4*i,4) for i in range(18,24))
        assert self.packet(len(expected)) == expected
        assert self.r[2] == CURSOR+4*len(expected)
        assert self.get(SIZES+player,1) == updated
        assert self.get(MASK,2) == (0x5500 if terminal else self.mask)
        assert [(p,n) for p,n in self.writes if not self.STACK-40 <= p <= self.STACK-n] == writes
        return self.visits


class PlayerOverlayDrawTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (C/'src/game_A9D90.c').read_text()
        start = src.rindex('typedef struct {', 0, src.index('} PlayerOverlayView;'))
        cls.fragment = '#include <ultra64.h>\nextern s32 D_800BE628, D_800D18A4;\nextern u16 D_800D18A2;\n'
        cls.fragment += src[start:src.index('\n}',src.index('Gfx *func_1507DB6C('))+2] + '\n'
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>184I', cls.rom, 0xAB01C)

    def test_compiler_and_caller(self):
        (self.path/'u.c').write_text(self.fragment)
        (self.path/'include').symlink_to(C/'include', target_is_directory=True)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 -woff 649,838'
        args += ' -I include -I include/2.0L -I include/2.0L/PR -I include/libc -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        for obj in (self.path/'u.o', C/'build/src/game_A9D90.c.o'):
            data, refs = payload(obj, FN)
            self.assertEqual(len(refs), 15)
            self.assertEqual(tuple(bound_blob(data, refs)), self.gold)
        elf = (C/'build/conker.us.elf').read_bytes()
        for address, size in [(ENTRY,736),(0x15019BB8,272)]:
            pos = elf_slot_offset(elf,address,size)
            rom = address-0x15000000+0x2D4B0
            self.assertEqual(elf[pos:pos+size], self.rom[rom:rom+size])
        self.assertEqual(struct.unpack_from('>III',elf,elf_slot_offset(elf,0x15019C84,12)),
                         (0x0D41F6DB,0x02002825,0x00402025))

    def test_retail_cursor_and_writes(self):
        visits = set()
        edges = [(1.25,238.5,-.5,320.), (-12.5,3.,-50.25,3.5), (0.,0.,0.,0.)]
        for case in itertools.product(range(4), range(2), (0,1,3,4,5,55,56,57,60,250,252,255), edges):
            visits.update(OverlayGuest([0.,0.,0.]).simulate(self.gold,*case))
        # The denominator is twice the positive radius, so neither divide trap
        # nor the overflow check after the zero-divisor trap is reached.
        self.assertEqual(set(range(184))-visits, {170,174,175,176})

    def test_native_overlay(self):
        fixture = self.fragment + r"""
Gfx D_80086B80[1];
u8 D_D0F[1];
s32 D_800BE628, D_800D18A4;
u16 D_800D18A2;
static Gfx out[13];
static int slot, stage, error;
static u16 mask;
static PlayerOverlayView views[4];

u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    if (stage++ || id!=(s32)D_D0F || extent || priority!=3 || retain) error=1;
    if (out[0].words.w0!=0xDE000000 || out[0].words.w1!=(u32)D_80086B80) error=2;
    D_800D18A2=mask;
    return 0x80408000;
}
void func_15181DC8(s32 player) {
    if (stage++!=1 || player!=slot || D_800D18A2!=0x5500 || out[8].words.w1!=0x0F0A4004) error=3;
}
void func_1517EE40(s32 r, s32 g, s32 b, s32 ticks, s8 mode, s32 player) {
    if (stage++!=2 || player!=slot || ticks!=120 || r || g || b || mode) error=4;
}
int run(void) {
    u8 *sizes=(u8 *)&D_800D18A4;
    D_800BE628=(s32)views;
    for (slot=0;slot<4;slot++)
    for (int shrink=0;shrink<2;shrink++)
    for (int size=0;size<256;size++) {
        for (int i=0;i<13;i++) out[i].words.w0=out[i].words.w1=0x55555555;
        for (int i=0;i<4;i++) sizes[i]=170;
        sizes[slot]=size;
        stage=0;
        mask=0x5500 | (shrink<<slot);
        D_800D18A2=mask^(1<<slot);
        views[slot].top=-12.5f;
        views[slot].bottom=3.0f;
        views[slot].left=1.25f;
        views[slot].right=317.5f+slot;
        Gfx *end=func_1507DB6C(out,slot);
        if (error) return error;
        int done=shrink && size<4;
        if (stage!=(done?3:1) || end!=out+(done?9:12)) return 5;
        if (D_800D18A2!=(done?0x5500:mask)) return 6;
        int value=done?size:shrink?size-4:(size+4)&255;
        if (!shrink && value>60) value=60;
        for (int i=0;i<4;i++) if (sizes[i]!=(i==slot?value:170)) return 7;
        u32 expected[26]={SETUP_WORDS};
        expected[1]=(u32)D_80086B80;
        for (int i=18;i<26;i++) expected[i]=0x55555555;
        if (!done) {
            int x=636+slot*2, y=-18, radius=value+4;
            expected[18]=0xE4000000 | ((x+radius)&4095)<<12 | ((y+radius)&4095);
            expected[19]=((x-radius)&4095)<<12 | ((y-radius)&4095);
            expected[20]=0xE1000000;
            expected[21]=0;
            expected[22]=0xF1000000;
            expected[23]=(65536/radius)*0x10001;
        }
        for (int i=0;i<13;i++)
            if (out[i].words.w0!=expected[2*i] || out[i].words.w1!=expected[2*i+1]) return 8+i;
    }
    return 0;
}
"""
        src = self.path/'native.c'
        src.write_text(fixture.replace('SETUP_WORDS', ','.join(map(hex,SETUP))) + START)
        binary = self.path/'native'
        proc = subprocess.run([*native_command('-O2', False), '-fno-strict-aliasing', '-mstackrealign',
                               str(src), '-o', str(binary)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=10)
        self.assertEqual(result.returncode, 0, 'native overlay fixture failed')
