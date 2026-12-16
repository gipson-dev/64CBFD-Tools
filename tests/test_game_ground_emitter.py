"""Exercise surface effect dispatch with controlled allocators and random draws."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating, signed
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START
from tools.tests.test_game_record_ground_effect import rem

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, STYLE, SLOT, TRI = 0x150e4550, 0x800a1070, 0x800d9963, 0x210000
RNG, QUAD, INDIRECT, SECOND = 0x151ef610, 0x15171d4c, 0x15171f04, 0x150e4e04
POSITION, CLEAR, COLOR, SUBMIT = 0x151c329c, 0x100226f0, 0x1516865c, 0x15168800
FRAME = STACK-280
PACKET = FRAME+96
XYZ = (bits(-111.875), bits(33.25), bits(123.5))
CASES = [(kind, mode, flags, roll) for kind in range(20) for mode in range(3)
         for flags in range(8) for roll in (-1, 0, 99, 100)]
MASK = 0xffffffff


def model(table, case):
    kind, mode, flags, roll = case
    sprite, image, chance, secondary, low, span = struct.unpack_from('>HH4B', table, kind*8)
    tri = TRI if flags & 1 else 0
    slot = 255 if flags & 2 else 2
    events = []
    if image:
        events.append((RNG,))
        factor = struct.unpack_from('>f', table, 172+4*mode)[0]
        scale = int(floating(bits(factor*(low+1+rem(roll, span)))))
        life = 120 if mode == 1 else 30
        if image == 19:
            events.append((QUAD, *XYZ, 30, 0, 19, 0, 0, scale, 15, 85, 0, 255, 0))
        elif tri:
            events.append((INDIRECT, *XYZ, tri, life, 0xb5ad, image, scale, 0, 0, 0, 255, 0))
        else:
            events.append((QUAD, *XYZ, life, 0xb5ad, image, 0, 0, scale, 0, 0, 0, 255, 0))
    if secondary:
        events.append((SECOND, *XYZ, secondary | (0x8000 if flags & 4 else 0), mode, tri, slot))
    if mode:
        events.append((RNG,))
    placed = mode != 0 and rem(roll, 100) < chance
    if placed:
        events.append((POSITION, FRAME+84, 255, 1))
    if sprite:
        events.extend([(CLEAR, PACKET, 168), (COLOR, PACKET, 180, 180, 180, 255),
                       (SUBMIT, PACKET, 255, 0)])
    state = 0x5a if slot == 255 else (100 if placed else 0)
    return events, state


class Emitter(CameraRibbonOracle):
    def __init__(self, code, table, case):
        kind, mode, flags, self.roll = case
        memory = dict.fromkeys(range(STACK-384, STACK+96), 0x5a)
        memory.update(dict.fromkeys(range(SLOT-8, SLOT+100), 0x5a))
        memory.update(enumerate(table, STYLE))
        for i, v in enumerate((kind | (0x8000 if flags & 4 else 0), TRI if flags & 1 else 0,
                               255 if flags & 2 else 2)):
            put(memory, STACK+16+4*i, v)
        super().__init__(code, memory, entry=ENTRY, args=(0, 0, XYZ[2], mode))
        self.f[12], self.f[14] = XYZ[:2]
        self.packet = bytearray(168)
        self.packet[132:136] = table[160+mode*4:164+mode*4]
        struct.pack_into('>hhhHH', self.packet, 140, -111, 33, 123, 1, 1)
        struct.pack_into('>H', self.packet, 152, 0x2a00)
        self.packet[160] = table[8*kind+1]
        self.packet[162], self.packet[164] = 13, 255
        self.events.clear()

    def execute(self, word):
        if word & 0xfc0007ff == 0x1a:
            x, y = (signed(self.r[word >> shift & 31]) for shift in (21, 16))
            self.hi, self.lo = (rem(x, y) & MASK, int(x/y) & MASK) if y else (x & MASK, 0)
        elif word & 0xffff07ff == 16:
            self.r[word >> 11 & 31] = self.hi
        elif word & 0xfc00003f == 13:
            raise ZeroDivisionError(word >> 16 & 0x3ff)
        else:
            super().execute(word)

    def record_call(self, t):
        assert self.r[29] == FRAME
        count = {RNG: 0, QUAD: 14, INDIRECT: 13, SECOND: 7, POSITION: 3,
                 CLEAR: 2, COLOR: 5, SUBMIT: 3}[t]
        args = list(self.arguments(count))
        if t in (QUAD, INDIRECT, SECOND):
            args[:2] = [self.f[12], self.f[14]]
        self.calls.append((t, *args))

    def hook(self, t):
        if t == CLEAR:
            assert self.arguments(2) == (PACKET, 168)
            for i in range(168):
                self.put(PACKET+i, 0, 1)
        if t in (COLOR, SUBMIT):
            assert bytes(self.memory[PACKET+i] for i in range(168)) == self.packet
            if t == COLOR:
                self.put(PACKET, 0x12345678, 4)
                self.packet[:4] = bytes.fromhex('12345678')
        if t == POSITION:
            assert tuple(read(self.memory, FRAME+84+4*j) for j in range(3)) == (XYZ[0], bits(53.25), XYZ[2])
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20
        for j in range(4):
            self.put(FRAME+4*j, 0xbad00000+j, 4)
        self.r[2] = (self.roll if t == RNG else 0xabcde) & MASK


class EmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>246I', rom, 0x111a00))
        cls.table = rom[0x245b30:0x245be8]

    def test_paths(self):
        visited = set()
        for case in CASES:
            g = Emitter(self.code, self.table, case)
            events, state = model(self.table, case)
            old = g.memory.copy()
            old[SLOT+56] = state
            g.run()
            self.assertEqual(g.calls, events, case)
            self.assertEqual({p: b for p, b in g.memory.items() if not FRAME <= p < STACK+16},
                             {p: b for p, b in old.items() if not FRAME <= p < STACK+16})
            visited.update(g.visits)
        self.assertEqual([j for j in range(246) if ENTRY+j*4 not in visited], [34, 38, 39, 40])

    def test_zero_range(self):
        bad = bytearray(self.table)
        bad[15] = 0
        with self.assertRaisesRegex(ZeroDivisionError, '7'):
            Emitter(self.code, bad, (1, 1, 1, 99)).run()

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        start = elf_slot_offset(elf, ENTRY, 984)
        self.assertEqual(list(struct.unpack_from('>246I', elf, start)), self.code)
        start = elf_slot_offset(elf, STYLE, 184)
        self.assertEqual(elf[start:start+184], self.table)
        data, refs = payload(C/'build/src/game/generated_111670.c.o', 'func_150E4550')
        self.assertEqual(len(refs), 20)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E4550']
        self.assertEqual([int(r['offset'], 16)//4 for r in rows], [169, 170])

    def test_native(self):
        owner = (C/'src/game/translation_units/111670_ground_scatter.c').read_text()
        start = owner.index('typedef struct {\n    u16 sprite;')
        source = '#include <ultra64.h>\ns32 func_151EF610(void);\n'+owner[start:owner.index('/* Secondary ground particles', start)]
        styles = [struct.unpack_from('>HH4B', self.table, i*8) for i in range(20)]
        source += '\nGroundStyle111670 D_800A1070[] = {' + ','.join(
            '{'+','.join(map(str, row))+'}' for row in styles) + '};\n'
        source += """
typedef char SpriteSize[sizeof(GroundSprite111670)==168 ? 1 : -1];
typedef char StyleSize[sizeof(GroundStyle111670)==8 ? 1 : -1];
typedef char EmitterABI[__builtin_types_compatible_p(__typeof__(func_150E4550),
                             void(f32,f32,f32,s32,u32,u8 *,s32)) ? 1 : -1];
f32 D_800A111C[]={0.33f,1.f,2.f};
u16 D_800A1110[][2]={{128,96},{256,256},{384,384}};
u8 D_800D9963[4][28];
static int failed, rng, quad, indirect, secondary, placed, cleared, colored, sent;
static int kind, mode, flags, roll, slot, scale;
static u8 buffer[12], *tri;
static GroundStyle111670 *s;
static GroundSprite111670 *packet;
static void xyz(f32 x, f32 y, f32 z) {
    if(x!=-111.875f || y!=33.25f || z!=123.5f) failed=1;
}
s32 func_151EF610(void) { rng++; return roll; }
void func_15171D4C(f32 x,f32 y,f32 z,s16 life,u16 color,u8 img,f32 angle,
                   s32 r,s32 size,s32 fl,s32 step,s32 alt,u8 id,s32 ctx) {
    xyz(x,y,z);
    int special=s->image==19;
    if(quad++ || life!=(special || mode!=1 ? 30 : 120) || color!=(special?0:0xb5ad) ||
       img!=s->image || angle || r || size!=scale || fl!=(special?15:0) ||
       step!=(special?85:0) || alt || id!=255 || ctx) failed=2;
}
void func_15171F04(f32 x,f32 y,f32 z,void *v,s16 life,u16 color,u8 img,s32 size,
                   s32 fl,s32 step,s32 alt,u8 id,s32 ctx) {
    xyz(x,y,z);
    if(indirect++ || v!=tri || life!=(mode==1?120:30) || color!=0xb5ad ||
       img!=s->image || size!=scale || fl || step || alt || id!=255 || ctx) failed=3;
}
void func_150E4E04(f32 x,f32 y,f32 z,s32 tag,s32 m,u8 *v,s32 id) {
    xyz(x,y,z);
    if(secondary++ || tag!=(s->secondary | (flags&4 ? 0x8000 : 0)) ||
       m!=mode || v!=tri || id!=slot) failed=4;
}
void func_151C329C(f32 *pos,s32 id,s32 flag) {
    xyz(pos[0],pos[1]-20,pos[2]);
    if(placed++ || id!=255 || flag!=1) failed=5;
}
void bzero(void *p, int size) {
    if(cleared++ || size!=168) failed=6;
    packet=p;
    for(int i=0;i<168;i++) ((u8 *)p)[i]=0;
}
void func_1516865C(void *p,u8 red,u8 green,u8 blue,u8 alpha) {
    if(colored++ || p!=packet || red!=180 || green!=180 || blue!=180 || alpha!=255) failed=7;
    u8 expected[168] __attribute__((aligned(2)))={0};
    u16 *h=(u16 *)expected;
    h[66]=D_800A1110[mode][0]; h[67]=D_800A1110[mode][1];
    h[70]=(u16)-111; h[71]=33; h[72]=123; h[73]=h[74]=1; h[76]=0x2a00;
    expected[160]=s->sprite; expected[162]=13; expected[164]=255;
    for(int i=0;i<168;i++) if(((u8 *)p)[i]!=expected[i]) failed=8;
    ((u8 *)p)[0]=77;
}
void *func_15168800(void *p,u8 a,s32 b) {
    if(sent++ || p!=packet || ((u8 *)p)[0]!=77 || a!=255 || b) failed=9;
    return 0;
}
static int run(void) {
    for(kind=0;kind<20;kind++) for(mode=0;mode<3;mode++)
    for(flags=0;flags<8;flags++) for(int i=0;i<4;i++) {
        roll=i>=2 ? 97+i : i-1;
        s=D_800A1070+kind;
        tri=flags&1 ? buffer : 0;
        slot=flags&2 ? 255 : 2;
        D_800D9963[2][0]=90;
        rng=quad=indirect=secondary=placed=cleared=colored=sent=0;
        scale=s->image ? (int)(D_800A111C[mode]*(roll%s->range+s->minimum+1)) : 0;
        func_150E4550(-111.875f,33.25f,123.5f,mode,kind|(flags&4?0x8000:0),tri,slot);
        int ok=mode && roll%100<s->chance;
        if(failed) return failed;
        if(rng!=!!s->image+!!mode || quad!=(s->image && (s->image==19 || !tri)) ||
           indirect!=(s->image && s->image!=19 && tri) || secondary!=!!s->secondary ||
           placed!=ok || cleared!=!!s->sprite || colored!=cleared || sent!=cleared ||
           D_800D9963[2][0]!=(slot==255?90:ok?100:0)) return 10;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'emit.c', Path(temp)/'emit'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-mstackrealign', '-fno-strict-aliasing', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
