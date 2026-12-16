"""Check the ring child emitter against the US instructions and in native C."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY, TABLE = 'func_15198D88', 0x15198D88, 0x800A8728
OWNER, POINT, PAYLOAD = 0x210000, 0x220000, 0x230000
FLOAT, INTEGER, ANGLE, EMIT = 0x150ADA68, 0x150ADA20, 0x151423D8, 0x15147DA0
ORDER = (FLOAT, INTEGER, INTEGER, ANGLE, ANGLE, ANGLE, ANGLE,
         INTEGER, INTEGER, FLOAT, FLOAT, EMIT)
DRAWS = (0, 63, 64, 255, 256, 0x80000001, 0xFFFFFFFF, 0x12345678)
PRESETS = ((20., .114, .506, 5., 12., 0., .47, 55, 10, 3, 7),
           (20., .5, .8, 5., 5., 1., 1., 17, 10, 3, 2),
           (2., -1., .125, .25, 1., 0., 2., -8, 0, 4, 0),
           (-7., .875, 2., -1., .5, 8., -3., 100, 13, 245, 64),
           (1.25, .5, -3., 4., -5., .5, .25, 32766, 31, -2, 255))
CASES = [(i, phase, change, seed) for i in range(len(PRESETS))
         for phase in (0., 1., 1.25, 2., 2.25, 4.5)
         for change in (0, 1) for seed in range(4)]
# Initialized fields only. The callee receives three separate stack objects.
FIELDS = ([(232+i, 4) for i in (0, 4, 8)]+[(244, 2), (246, 2), (253, 1)]
          + [(200+i, 4) for i in range(0, 20, 4)]+[(224+i, 1) for i in range(4)]
          + [(264+i, 4) for i in range(0, 28, 4)]+[(292, 1), (293, 1)])


class ChildGuest(GridGuest):
    entry, frame, order = ENTRY, 296, ORDER
    selector, counter = 0x74, 0x7C
    presets, table, layout = PRESETS, TABLE, '>7f4h'
    origin = (4.5, 12., -7.)

    def execute(self, w):
        op, rs, rt, rd = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31
        if op == 0 and w & 63 == 27:
            self.lo, self.hi = divmod(self.r[rs], self.r[rt])
        elif op == 0 and w & 63 == 16:
            self.r[rd] = self.hi
        elif op == 17 and rs == 16 and w & 63 == 60:
            self.less = floating(self.f[rd]) < floating(self.f[rt])
        else:
            super().execute(w)

    def intercept(self, target):
        sp = self.STACK-self.frame
        assert self.r[29] == sp and self.order[self.calls % len(self.order)] == target
        self.calls += 1
        a, b, c, d = self.r[4:8]
        result = 0
        if target == INTEGER:
            result = DRAWS[self.draw % 8]
            self.draw += 1
        elif target == ANGLE:
            assert a < 256
            self.angles.append(a)
            result = bits((a-128)/128.)
        elif target == FLOAT:
            result = bits((self.sample % 8)/8.)
            self.sample += 1
        else:
            self.capture(sp, a, b, c, d)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.f[:20] = [bits(-99.)]*20
        if target in (FLOAT, ANGLE):
            self.f[0] = result
        else:
            self.r[2] = result

    def capture(self, sp, a, b, c, d):
        assert (a, b, c, d) == (sp+232, sp+200, 0, 1)
        args = [self.get(sp+i, 4) for i in range(16, 60, 4)]
        assert args[:9] == [0]*7+[sp+264, 0]
        self.events.append(self.angles+args[9:]+[self.get(sp+i, n) for i, n in FIELDS])
        self.angles = []
        if self.change:
            # The next iteration uses the captured preset and payload, but
            # reloads live coordinates and retains the same request object.
            self.put(OWNER+0x98, PAYLOAD+256, 4)
            self.put(PAYLOAD+self.selector, 3, 1)
            self.put(OWNER+16, bits(-3.5), 4)
            self.put(POINT+8, bits(35.), 4)
            self.put(OWNER+12, 243, 1)
            self.put(OWNER+1, 129, 1)
            self.put(a, bits(-11.), 4)
            self.put(b+25, 9, 1)
            self.put(sp+264, 3, 4)

    def simulate(self, words, case):
        preset, phase, self.change, seed = case
        self.calls, self.draw, self.sample, self.angles = 0, seed, seed, []
        self.r[4:6] = [OWNER, POINT]
        self.memory.update(enumerate(bytes([165])*self.frame, self.STACK-self.frame))
        self.put(OWNER+0x98, PAYLOAD, 4)
        self.put(OWNER+1, 253, 1)
        self.put(OWNER+12, 128, 1)
        self.put(PAYLOAD+self.selector, preset, 1)
        self.put(PAYLOAD+self.counter, bits(phase), 4)
        for addr, values in ((OWNER+16, self.origin), (POINT, (-2., 13., 9.))):
            for i, f in enumerate(values):
                self.put(addr+i*4, bits(f), 4)
        for i, row in enumerate(self.presets):
            self.memory.update(enumerate(struct.pack(self.layout, *row), self.table+i*struct.calcsize(self.layout)))
        pc = 0
        for _ in range(950):
            w = words[pc]
            if w >> 26 == 5 or w >> 16 == 0x4501:
                take = self.less if w >> 26 == 17 else self.r[w >> 21 & 31] != self.r[w >> 16 & 31]
                self.execute(words[pc+1])
                pc += 1+half(w) if take else 2
            elif w >> 26 == 3:
                self.r[31] = self.entry+pc*4+8
                self.execute(words[pc+1])
                self.intercept(0x10000000 | (w & 0x3FFFFFF)*4)
                pc += 2
            elif w == 0x03E00008:
                self.execute(words[pc+1])
                break
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('child emitter failed to return')
        assert self.calls == len(self.order)*len(self.events)
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert self.f[20:] == self.saved
        assert all(self.STACK-self.frame <= a <= self.STACK-n or (a, n) == (PAYLOAD+self.counter, 4)
                   for a, n in self.writes)
        return self.events, self.get(PAYLOAD+self.counter, 4)


class RingChildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>201I', cls.rom, 0x1C6238))
        source = (C/'src/game/generated_1C2C60.c').read_text()
        cls.types = source[source.index('typedef struct { f32 axis[3]; } EffectPoint15196438;'):
                           source.index('extern EffectPreset15196438')]
        start = source.index('typedef struct {\n    f32 radius, speed, speedRange;')
        cls.fragment = source[start:source.index('\n}', source.index('void func_15198D88(', start))+2]

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        raw, refs = payload(C/'build/src/game/generated_1C2C60.c.o', FN)
        self.assertEqual((syms[FN], syms['D_800A8728'], len(refs)), (ENTRY, TABLE, 14))
        self.assertEqual(bound_blob(raw, refs, syms), self.words)
        for addr, size in ((ENTRY, 201), (0x15196B4C, 383), (INTEGER, 18),
                           (FLOAT, 25), (ANGLE, 27), (EMIT, 70)):
            start = addr-0x15000000+0x2D4B0
            offset = elf_slot_offset(self.elf, addr, size*4)
            self.assertEqual(self.elf[offset:offset+size*4], self.rom[start:start+size*4])
        self.assertEqual(struct.unpack_from('>2I', self.rom, 0x1C4254), (0x0D466362, 0x02802825))
        data = b''.join(struct.pack('>7f4h', *r) for r in PRESETS[:2])
        pos = elf_slot_offset(self.elf, TABLE, len(data))
        self.assertEqual(data, self.rom[0x24D1E8:0x24D230])
        self.assertEqual(data, self.elf[pos:pos+len(data)])
        self.assertFalse(any(line.split(',')[1:2] == [FN]
                             for line in (C/'retail_word_patches.us.csv').read_text().splitlines()))

    def oracle(self, case):
        return ChildGuest([0., 0., 0.]).simulate(self.words, case)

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
                yaw, pitch = (DRAWS[(seed+4*i+j) % 8] & 255 for j in (0, 1))
                self.assertEqual(event[:4], [(yaw-64) & 255, yaw, (pitch-64) & 255, pitch])
                self.assertEqual(event[4:6], [243, 129] if change and i else [128, 253])
                self.assertEqual(event[6], bits(-11. if change and i else 4.5))
                self.assertEqual(event[-9:], [3 if change and i else 0, 1, 0x160600, 3, 16, 128, 32, 0, 9])

    def test_native(self):
        rows = []
        for case in CASES:
            events, final = self.oracle(case)
            index, phase, change, seed = case
            rows.append((index, bits(phase), change, seed, final, len(events), events))
        source = '#include <ultra64.h>\n#include "structs.h"\n'+self.types
        source += 's32 func_150ADA20(void);\n'+self.fragment
        source += """
ChildPreset15198D88 D_800A8728[] = """+array(PRESETS)+""";
static const u32 values[] = """+array(DRAWS)+""";
static const u32 order[] = """+array(ORDER)+""";
static const struct Fixture {
    u32 index, phase, change, seed, final, count, events[4][30];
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
    if(order[step++%12]!=target) bad=1;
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
u8 *func_15147DA0(void *a,void *b,s32 c,s32 d,s32 e,s32 f,s32 g,s32 h,s32 i,s32 j,
                  s32 k,void *l,s32 m,u8 n,s32 o) {
    EffectRequest15196438 *r=a;
    ChildMotion15198D88 *p=b;
    ChildRender15198D88 *v=l;
    check(0x15147DA0);
    if(c || d!=1 || e || f || g || h || i || j || k || m || calls>=row->count || angle!=4) {
        bad=1;
        return 0;
    }
    const u32 args[]={
        angles[0],angles[1],angles[2],angles[3],n,o,
        raw(r->point.axis[0]),raw(r->point.axis[1]),raw(r->point.axis[2]),
        (u16)r->lifetime,r->flags,r->count,raw(p->gravity),raw(p->velocityX),
        raw(p->velocityY),raw(p->velocityZ),raw(p->threshold),p->flags,p->kind,p->channel,p->alpha,
        v->field00,v->field04,v->flags,v->field0C,v->field10,v->field14,v->field18,v->field1C,v->field1D
    };
    for(int x=0;x<30;x++) if(args[x]!=row->events[calls][x]) bad=1;
    angle=0;
    calls++;
    if(row->change) {
        owner.payload=&other;
        original.field74=3;
        owner.point.axis[0]=-3.5f;
        point[2]=35;
        owner.pad[12]=243;
        owner.pad[1]=129;
        r->point.axis[0]=-11;
        p->kind=9;
        v->field00=3;
    }
    return 0;
}
int run(void) {
    if(sizeof(ChildPreset15198D88)!=36 || sizeof(ChildMotion15198D88)!=32 ||
       sizeof(ChildRender15198D88)!=32 || sizeof(EffectPayload15196438)!=144) return 1;
    for(row=fixtures;row<fixtures+240;row++) {
        draw=sample=row->seed;
        step=calls=bad=angle=0;
        owner.pad[1]=253;
        owner.pad[12]=128;
        owner.point=(EffectPoint15196438){{4.5f,12,-7}};
        point[0]=-2; point[1]=13; point[2]=9;
        owner.payload=&original;
        original.field74=row->index;
        original.field7C=(FloatBits){.u=row->phase}.f;
        other.field7C=0;
        func_15198D88((u8 *)&owner,point);
        if(bad || calls!=row->count || step!=12*calls || raw(original.field7C)!=row->final ||
           other.field7C!=0) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'child.c', Path(temp)/'child'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native ring child fixture failed')
