"""Check the second ring emitter's compact sprite packet against retail MIPS."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
from tools.tests.test_game_ring_child import (
    ANGLE, DRAWS, FLOAT, INTEGER, OWNER, PAYLOAD, POINT, ChildGuest,
)

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY, TABLE = 'func_151990AC', 0x151990AC, 0x800A8770
EMIT, TEXTURE = 0x15167D84, 0x80090514
ORDER = (FLOAT, INTEGER, INTEGER, ANGLE, ANGLE, ANGLE, ANGLE, INTEGER, INTEGER, INTEGER, EMIT)
# The first two presets are from the ROM. The remaining rows exercise bounds.
PRESETS = ((45.19, 40., 25., -314, 186, 8, 11, 385, 386),
           (40., 30., 20., -100, 70, 10, 20, 200, 150),
           (0., -2.5, 0., -7, 0, -8, 0, 23, 0),
           (4.25, 1.125, 2., -32, 31, 126, 63, 32760, 63),
           (12., -3., 4.25, 12, 6, -100, 255, 33, 10))
CASES = [(i, phase, change, seed) for i in range(len(PRESETS))
         for phase in (0., 1., 1.25, 2., 2.25, 4.5)
         for change in (0, 1) for seed in range(4)]
# Match initialized fields by offset and width to avoid comparing host padding.
FIELDS = ([(i, 2) for i in range(12, 26, 2)]+[(i, 1) for i in range(28, 32)]
          + [(i, 2) for i in range(32, 42, 2)]+[(42, 1)]
          + [(i, 1) for i in range(44, 51)]+[(52, 2)])


class SpriteGuest(ChildGuest):
    entry, frame, order = ENTRY, 208, ORDER
    selector, counter = 0x80, 0x88
    presets, table, layout = PRESETS, TABLE, '>3f6h'
    origin = (4.5, -12.75, -7.25)

    def capture(self, sp, a, b, c, d):
        assert (a, b, c, d) == (sp+148, 0, 0, 0xFFFFFFFF)
        assert self.get(a, 4) == TEXTURE
        args = [self.get(sp+i, 4) for i in (16, 20)]
        self.events.append(self.angles+args+[self.get(a+i, n) for i, n in FIELDS])
        self.angles = []
        if self.change:
            self.put(OWNER+0x98, PAYLOAD+256, 4)
            self.put(PAYLOAD+self.selector, 3, 1)
            self.put(OWNER+16, bits(-3.5), 4)
            self.put(POINT+8, bits(35.), 4)
            self.put(OWNER+12, 243, 1)
            self.put(OWNER+1, 129, 1)
            self.put(a+16, 123, 2)
            self.put(a+47, 15, 1)


class RingSpriteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>194I', cls.rom, 0x1C655C))
        source = (C/'src/game/generated_1C2C60.c').read_text()
        cls.types = source[source.index('typedef struct { f32 axis[3]; } EffectPoint15196438;'):
                           source.index('extern EffectPreset15196438')]
        start = source.rindex('typedef struct {', 0, source.index('} SpritePreset151990AC;'))
        cls.fragment = source[start:source.index('\n}', source.index('void func_151990AC(', start))+2]

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        raw, refs = payload(C/'build/src/game/generated_1C2C60.c.o', FN)
        self.assertEqual((syms[FN], syms['D_800A8770'], len(refs)), (ENTRY, TABLE, 15))
        self.assertEqual(bound_blob(raw, refs, syms), self.words)
        for addr, size in ((ENTRY, 194), (0x15196B4C, 383), (INTEGER, 18),
                           (FLOAT, 25), (ANGLE, 27), (EMIT, 34)):
            start = addr-0x15000000+0x2D4B0
            offset = elf_slot_offset(self.elf, addr, size*4)
            self.assertEqual(self.elf[offset:offset+size*4], self.rom[start:start+size*4])
        self.assertEqual(struct.unpack_from('>2I', self.rom, 0x1C4284), (0x0D46642B, 0x02802825))
        data = b''.join(struct.pack('>3f6h', *r) for r in PRESETS[:2])
        pos = elf_slot_offset(self.elf, TABLE, len(data))
        self.assertEqual(data, self.rom[0x24D230:0x24D260])
        self.assertEqual(data, self.elf[pos:pos+len(data)])
        self.assertFalse(any(line.split(',')[1:2] == [FN]
                             for line in (C/'retail_word_patches.us.csv').read_text().splitlines()))

    def oracle(self, case):
        return SpriteGuest([0., 0., 0.]).simulate(self.words, case)

    def test_guest(self):
        self.assertEqual(len(CASES), 240)
        for case in CASES:
            index, phase, change, seed = case
            events, final = self.oracle(case)
            count = 1
            while phase-count > 1:
                count += 1
            self.assertEqual(len(events), count)
            self.assertEqual(final, bits(phase-count))
            for i, event in enumerate(events):
                yaw, pitch = (DRAWS[(seed+5*i+j) % 8] & 255 for j in (0, 1))
                self.assertEqual(event[:4], [(yaw-64) & 255, yaw, (pitch-64) & 255, pitch])
                self.assertEqual(event[4:6], [243, 129] if change and i else [128, 253])
                self.assertEqual(event[8:11], [123 if change and i else 4, 0xFFF4, 0xFFF9])
                self.assertEqual(event[19], event[20])
                self.assertEqual(event[-8:], [255, 255, 255, 15 if change and i else 255, 0, 0, 0, 18])

    def test_native(self):
        rows = []
        for case in CASES:
            events, final = self.oracle(case)
            index, phase, change, seed = case
            rows.append((index, bits(phase), change, seed, final, len(events), events))
        source = '#include <ultra64.h>\n#include "structs.h"\n'+self.types
        source += 's32 func_150ADA20(void); f32 func_150ADA68(void); f32 func_151423D8(u8);\n'+self.fragment
        source += """
SpritePreset151990AC D_800A8770[] = """+array(PRESETS)+""";
u8 D_80090514[1];
static const int fields[][2] = """+array(FIELDS)+""";
static const u32 values[] = """+array(DRAWS)+""";
static const u32 order[] = """+array(ORDER)+""";
static const struct Fixture {
    u32 index, phase, change, seed, final, count, events[4][31];
} fixtures[] = """+array(rows)+""";
typedef union { f32 f; u32 u; } FloatBits;
static u32 raw(f32 f) { return (FloatBits){.f=f}.u; }
static const struct Fixture *row;
static EffectPayload15196438 original, other;
static struct {
    u8 pad[16];
    EffectPoint15196438 point;
    u8 gap[0x98-28];
    EffectPayload15196438 *payload;
} owner;
static f32 point[3];
static u32 step, draw, sample, calls, angles[4], angle, bad;
static void check(u32 target) {
    if(order[step++%11]!=target) bad=1;
}
s32 func_150ADA20(void) {
    check(0x150ADA20);
    return values[draw++%8];
}
f32 func_150ADA68(void) {
    check(0x150ADA68);
    return (sample++%8)*0.125f;
}
f32 func_151423D8(u8 a) {
    check(0x151423D8);
    angles[angle++%4]=a;
    return (a-128)*(1.0f/128);
}
u8 *func_15167D84(void *a,s32 b,s32 c,s8 d,u8 e,s32 f) {
    SpritePacket151990AC *packet=a;
    const u8 *bytes=a;
    u32 args[31];
    check(0x15167D84);
    if(b || c || d!=-1 || packet->texture!=D_80090514 || calls>=row->count || angle!=4) {
        bad=1;
        return 0;
    }
    for(int i=0;i<4;i++) args[i]=angles[i];
    args[4]=e;
    args[5]=f;
    for(int i=0;i<25;i++) {
        u32 val=0;
        for(int j=fields[i][1]-1;j>=0;j--) val=val*256+bytes[fields[i][0]+j];
        args[6+i]=val;
    }
    for(int i=0;i<31;i++) if(args[i]!=row->events[calls][i]) bad=1;
    angle=0;
    calls++;
    if(row->change) {
        owner.payload=&other;
        original.field80=3;
        owner.point.axis[0]=-3.5f;
        point[2]=35;
        owner.pad[12]=243;
        owner.pad[1]=129;
        packet->x=123;
        packet->alpha=15;
    }
    return 0;
}
int run(void) {
    if(sizeof(SpritePreset151990AC)!=24 || sizeof(SpritePacket151990AC)!=56 ||
       sizeof(EffectPayload15196438)!=144 || sizeof(fields)/8!=25) return 1;
    for(row=fixtures;row<fixtures+240;row++) {
        draw=sample=row->seed;
        step=calls=bad=angle=0;
        owner.pad[1]=253;
        owner.pad[12]=128;
        owner.point=(EffectPoint15196438){{4.5f,-12.75f,-7.25f}};
        point[0]=-2; point[1]=13; point[2]=9;
        owner.payload=&original;
        original.field80=row->index;
        original.field88=(FloatBits){.u=row->phase}.f;
        other.field88=0;
        func_151990AC((u8 *)&owner,point);
        if(bad || calls!=row->count || step!=11*calls || raw(original.field88)!=row->final ||
           other.field88!=0) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'sprite.c', Path(temp)/'sprite'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native ring sprite fixture failed')
