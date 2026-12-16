"""Check the ground particle packet, slot updates and ordered helper calls."""
import math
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
ENTRY, STYLE, SLOT, TRI = 0x150e4e04, 0x800a1070, 0x800d9960, 0x210000
CLEAR, PLANE, MATRIX, PROJECT = 0x100226f0, 0x15049350, 0x150440a0, 0x150a7960
RNG, SAMPLE, COS, SIN, SEND, NEXT = 0x151ef610, 0x150ada68, 0x15048a40, 0x150489b0, 0x15167d84, 0x150e5558
FRAME = STACK-360
PACKET, MAT = FRAME+152, FRAME+208
XYZ = (bits(-111.875), bits(33.25), bits(123.5))
VERTICES = (-10, 22, -33, 44, -55, 66, -77, 88, 99)
NORMAL = 0x800cc210
NORMALS = (None, (0, 0, 0), (-3, 0, 4), (0, 2, 0), (-4, -3, 0),
           (0, 0, 0.00005), (0, -1, 0), (0, 0, 0.0001), (1, 3, 0))
DRAWS = (-257, 0, 5, 2, -5, -256, 257, 7, 1)
SAMPLES = (0.25, 0.125, 0.875, 0.0)
CASES = [(k, m, n, slot, stop, seed, flag) for k in (4, 5, 8, 9, 10, 17, 19)
         for m in range(3) for n in (0, 2, 3)
         for slot, stop, seed, flag in ((2, 0, 0, 0), (2, 1, 3, 0), (255, 3, 1, 0), (2, 0, 2, 32768))]
CASES += [(5, 2, n, 2, 2, seed, 0) for n in range(len(NORMALS)) for seed in range(9)]
MASK = 0xffffffff


def f32(x):
    return floating(bits(x))


def model(table, case):
    kind, mode, n, slot, stop, seed, flag = case
    events = [(CLEAR, PACKET, 56)]
    writes = {}
    tilted = False
    if n:
        events.append((PLANE, *map(bits, VERTICES)))
        normal = [f32(x) for x in NORMALS[n]]
        length = f32(math.sqrt(f32(sum(f32(x*x) for x in normal))))
        if length < f32(0.0001):
            return events, writes
        direction = [f32(-x/length) for x in normal]
        tilted = slot != 255 and abs(direction[1]) < f32(0.9)
    if tilted:
        events.append((MATRIX, MAT, 0, 0, 0, *map(bits, direction), 0, bits(1), 0))
        outputs = [SLOT+28*slot+i for i in (16, 20, 24)]
        events.append((PROJECT, MAT, 0, 0, bits(1), *outputs))
        for p, value in zip(outputs, (-0.5, 0.75, 0.25)):
            put(writes, p, bits(value))
    elif slot != 255:
        writes[SLOT+28*slot+3] = 0
    if flag:
        return events, writes

    draws = iter(DRAWS[(seed+i) % 9] for i in range(64))
    samples = iter(SAMPLES[i % 4] for i in range(48))

    def draw():
        events.append((RNG,))
        return next(draws)

    def sample():
        events.append((SAMPLE,))
        return next(samples)

    scale = struct.unpack_from('>H', table, 162+mode*4)[0]/256
    low, span = (180, 200) if kind == 8 else (95*scale, 130*scale)
    texture = {17: 0x8009187c, 8: 0x80090520, 4: 0x800918a0, 9: 0x800918a0,
               10: 0x800918a0}.get(kind, 0x800918ac)
    base = 815 if mode == 1 else 407.5
    if mode == 2:
        base *= rem(draw(), 3)+1
    for index in range(1, 2 if mode == 1 else 13):
        speed = (base+957*sample())*(2 if mode == 2 else 1)
        angle = draw() & 255
        events.extend(((COS, angle), (SIN, angle)))
        dx, dy, dz = 0.75, 1, -0.5
        if tilted:
            events.append((PROJECT, MAT, bits(0.375), bits(-0.25), bits(1),
                           FRAME+288, FRAME+284, FRAME+280))
            dx, dy, dz = -0.5, 0.75, 0.25
        life = rem(draw(), 2)+386
        draw()
        packet = bytearray(56)
        struct.pack_into('>I', packet, 0, texture)
        struct.pack_into('>5h', packet, 16, -111, 33, 123, int(f32(speed*f32(dx*f32(0.315)))),
                         int(f32(speed*f32(dz*f32(0.315)))))
        struct.pack_into('>B5hb', packet, 31, 255, int(speed*dy), -373 if mode == 2 else -218,
                         int(low+sample()*span), int(low+sample()*span), life, 10)
        packet[44:48] = bytes([180, 180, 180, 255])
        events.append((SEND, PACKET, 0, 0, MASK, 255, 0, bytes(packet)))
        if index == stop:
            break
    if kind in (4, 5, 9) and draw() % 5 == 0:
        events.append((NEXT, *XYZ, bits(dx), bits(dy), bits(dz), kind, mode))
    return events, writes


class Particle(CameraRibbonOracle):
    def __init__(self, code, table, case):
        kind, mode, n, slot, self.stop, self.seed, flag = case
        self.sent = self.sample = 0
        memory = dict.fromkeys(range(STACK-384, STACK+96), 0x5a)
        memory.update(dict.fromkeys(range(SLOT-8, SLOT+100), 0x5a))
        memory.update(enumerate(table, STYLE))
        for i, v in enumerate((mode, TRI if n else 0, slot)):
            put(memory, STACK+16+4*i, v)
        for i in range(3):
            p = TRI+32+i*16
            put(memory, TRI+i*4, p)
            memory.update(enumerate(struct.pack('>hhh', *VERTICES[3*i:3*i+3]), p))
            put(memory, NORMAL+4*i, bits((NORMALS[n] or (0, 0, 0))[i]))
        super().__init__(code, memory, entry=ENTRY, args=(0, 0, XYZ[2], kind | flag))
        self.f[12], self.f[14] = XYZ[:2]
        self.events.clear()

    def execute(self, word):
        if word & 0xfc0007ff == 0x1a:
            x, y = (signed(self.r[word >> shift & 31]) for shift in (21, 16))
            self.hi, self.lo = (rem(x, y) & MASK, int(x/y) & MASK) if y else (x & MASK, 0)
        elif word & 0xffff07ff == 16:
            self.r[word >> 11 & 31] = self.hi
        elif word & 0xfc00003f == 13:
            raise ZeroDivisionError(word >> 16 & 0x3ff)
        elif word >> 21 == 0x230 and word & 63 in (4, 5):
            x = floating(self.f[word >> 11 & 31])
            self.f[word >> 6 & 31] = bits(abs(x) if word & 1 else math.sqrt(x))
        else:
            super().execute(word)

    def record_call(self, t):
        assert self.r[29] == FRAME
        count = {CLEAR: 2, PLANE: 9, MATRIX: 10, PROJECT: 7, RNG: 0, SAMPLE: 0,
                 COS: 1, SIN: 1, SEND: 6, NEXT: 8}[t]
        args = list(self.arguments(count))
        if t == NEXT:
            args[:2] = [self.f[12], self.f[14]]
        if t == SEND:
            args.append(bytes(self.memory[PACKET+i] for i in range(56)))
        self.calls.append((t, *args))

    def hook(self, t):
        value, result = 0xbad, 0
        if t == CLEAR:
            for i in range(56):
                self.put(PACKET+i, 0, 1)
        elif t == PROJECT:
            for p, v in zip(self.arguments(7)[4:], (-0.5, 0.75, 0.25)):
                self.put(p, bits(v), 4)
        elif t == RNG:
            value = DRAWS[self.seed % 9]
            self.seed += 1
        elif t == SAMPLE:
            result = SAMPLES[self.sample % 4]
            self.sample += 1
        elif t in (COS, SIN):
            result = 0.75 if t == COS else -0.5
        elif t == SEND:
            self.sent += 1
            value = int(self.sent != self.stop)
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20
        for j in range(4):
            self.put(FRAME+4*j, 0xbad00000+j, 4)
        self.r[2] = value & MASK
        self.f[0] = bits(result)


class ParticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>469I', rom, 0x1122b4))
        cls.table = rom[0x245b30:0x245c00]

    def test_paths(self):
        visited = set()
        for case in CASES:
            g = Particle(self.code, self.table, case)
            events, writes = model(self.table, case)
            old = g.memory.copy()
            old.update(writes)
            g.run()
            self.assertEqual(g.calls, events, case)
            self.assertEqual({p: b for p, b in g.memory.items() if not FRAME <= p < STACK+16},
                             {p: b for p, b in old.items() if not FRAME <= p < STACK+16})
            visited.update(g.visits)
        self.assertEqual([j for j in range(469) if ENTRY+j*4 not in visited], [221, 222, 223, 224])

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        start = elf_slot_offset(elf, ENTRY, 1876)
        self.assertEqual(list(struct.unpack_from('>469I', elf, start)), self.code)
        start = elf_slot_offset(elf, STYLE, 208)
        self.assertEqual(elf[start:start+208], self.table)
        data, refs = payload(C/'build/src/game/generated_111670.c.o', 'func_150E4E04')
        self.assertEqual(len(refs), 51)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E4E04']
        self.assertEqual([int(r['offset'], 16)//4 for r in rows], [*range(1, 17), 22, 23, 25, 294, 296,
                         313, 314, 315, 316, 368, 369, 371, 374, 380, 383])

    def test_native(self):
        owner = (C/'src/game/translation_units/111670_ground_scatter.c').read_text()
        body = owner[owner.index('/* Secondary ground particles'):owner.index('/* Ground follow-up')]
        vertices = owner[:owner.index('} GroundVertex111670;')].rsplit('typedef struct {', 1)[1]
        source = """#include <ultra64.h>
s32 func_151EF610(void);
void func_150A7960(f32 [4][4], f32, f32, f32, f32 *, f32 *, f32 *);
extern u8 D_800D9963[][28];
typedef struct {""" + vertices + '} GroundVertex111670;\n' + body
        source += '\nstatic const int cases[][7] = {' + ','.join(
            '{'+','.join(map(str, row))+'}' for row in CASES) + '};\n'
        source += 'u16 D_800A1112[][2] = {' + ','.join(
            '{%d,0}' % struct.unpack_from('>H', self.table, 162+4*m) for m in range(3)) + '};\n'
        source += """
typedef char Size[sizeof(GroundParticle111670)==56 && sizeof(GroundSlot111670)==28 ? 1 : -1];
f32 D_800CC210, D_800CC214, D_800CC218;
const f32 D_800A112C=815, D_800A1130=.0001f, D_800A1134=.9f, D_800A1138=.315f, D_800A113C=957;
GroundSlot111670 D_800D9960[3];
u8 D_800D9963[3][28], D_8009187C[1], D_800918A0[1], D_800918AC[1], D_80090520[1];
static const int draws[]={-257,0,5,2,-5,-256,257,7,1};
static const float samples[]={.25,.125,.875,0};
static const float normals[][3]={{0},{0},{-3,0,4},{0,2,0},{-4,-3,0},{0,0,.00005f},{0,-1,0},
                                 {0,0,.0001f},{1,3,0}};
static int n, sent, seed, stop, indexF, kind, mode, follow, projected, tilted, planned;
static int error;
void bzero(void *p, int size) {
    if (size!=56) error=1;
    for(int i=0;i<size;i++) ((u8 *)p)[i]=0;
}
f32 sqrtf(f32 x) { return __builtin_sqrtf(x); }
f32 fabsf(f32 x) { return __builtin_fabsf(x); }
s32 func_151EF610(void) { return draws[seed++%9]; }
f32 func_150ADA68(void) { return samples[indexF++%4]; }
void func_15049350(GroundPlane111670 p) {
    if(p.points[0][0]!=-10 || p.points[1][1]!=-55 || p.points[2][2]!=99) error=2;
    D_800CC210=normals[n][0]; D_800CC214=normals[n][1]; D_800CC218=normals[n][2];
    planned++;
}
f32 func_15048A40(u8 a) { return .75f; }
f32 func_150489B0(u8 a) { return -.5f; }
void func_150440A0(f32 m[4][4], f32 a,f32 b,f32 c,f32 x,f32 y,f32 z,f32 d,f32 e,f32 f) {
    if(a || b || c || d || e!=1 || f || !tilted) error=3;
    m[0][0]=42;
}
void func_150A7960(f32 m[4][4], f32 a,f32 b,f32 c,f32 *x,f32 *y,f32 *z) {
    if(!tilted || m[0][0]!=42 || a!=(projected?.375f:0) || b!=(projected?-.25f:0) || c!=1) error=4;
    *x=-.5f; *y=.75f; *z=.25f;
    projected++;
}
u8 *func_15167D84(void *p,s32 a,s32 b,s8 c,u8 d,s32 e) {
    GroundParticle111670 *q=p;
    u8 *texture=kind==8?D_80090520:kind==17?D_8009187C:
        (kind==4||kind==9||kind==10)?D_800918A0:D_800918AC;
    if(a || b || c!=-1 || d!=255 || e || q->texture!=texture || q->x!=-111 || q->y!=33 ||
       q->z!=123 || q->callbackIndex!=-1 || q->fadeStep!=10 || q->red!=180 || q->alpha!=255 ||
       q->accelerationY!=(mode==2?-373:-218) || q->remaining!=386+draws[(seed-2)%9]%2) error=5;
    float size=D_800A1112[mode][0]/256.f;
    float low=kind==8?180:95*size, range=kind==8?200:130*size;
    if(q->width!=(int)(low+range*samples[(indexF-2)%4]) ||
       q->height!=(int)(low+range*samples[(indexF-1)%4])) error=6;
    return ++sent==stop?0:p;
}
void func_150E5558(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,s32 k,s32 m) {
    if(k!=kind || mode!=m || x!=-111.875f || y!=33.25f || z!=123.5f ||
       dx!=(tilted?-.5f:.75f) || dy!=(tilted?.75f:1) || dz!=(tilted?.25f:-.5f)) error=7;
    follow++;
}
static int run(void) {
    GroundVertex111670 v[3]={{-10,22,-33,{0}}, {44,-55,66,{0}}, {-77,88,99,{0}}};
    GroundVertex111670 *tri[]={v,v+1,v+2};
    for(unsigned i=0;i<sizeof(cases)/sizeof(*cases);i++) {
        const int *t=cases[i];
        kind=t[0]; mode=t[1]; n=t[2]; stop=t[4]; seed=t[5];
        int slot=t[3], tiny=n==1 || n==5, limit=mode==1?1:12;
        tilted=slot!=255 && (n==2 || n==4 || n==7);
        int count=tiny || t[6]?0:stop && stop<limit?stop:limit;
        int extra=count && (kind==4 || kind==5 || kind==9);
        int after=seed+3*count+(count && mode==2);
        sent=indexF=follow=projected=planned=0;
        D_800D9963[2][0]=90; D_800D9960[2].x=0;
        func_150E4E04(-111.875f,33.25f,123.5f,kind|t[6],mode,n?(u8 *)tri:0,slot);
        if(error) return error;
        if(sent!=count || indexF!=3*count || seed!=after+extra || planned!=!!n ||
           projected!=tilted*(1+count) || follow!=(extra && !(draws[after%9]%5))) return 8;
        if(D_800D9963[2][0]!=(slot==255 || tiny || tilted?90:0) ||
           D_800D9960[2].x!=(tilted?-.5f:0)) return 9;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'emit.c', Path(temp)/'emit'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-fno-math-errno', '-mstackrealign', '-fno-strict-aliasing', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
