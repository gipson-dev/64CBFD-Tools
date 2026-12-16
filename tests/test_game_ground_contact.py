"""Exercise the ground contact callback, its registration and bounce vectors."""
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
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, CONSTANTS, NORMAL = 0x150e5810, 0x800a1160, 0x800cc210
PLANE, LENGTH, SCALE, DOT, SUB = 0x15049350, 0x150ad930, 0x15049148, 0x150ad900, 0x15048f58
FRAME, OBJECT, TRIANGLE = STACK-152, 0x210000, 0x230000
UNIT, TEMP, INCOMING = FRAME+64, FRAME+76, FRAME+88
VERTICES = (-32768, 21, -32, 43, -54, 65, 32767, 87, -98)
NORMALS = (None, (0, 0, 0), (0, 1, 0), (3, -4, 0), (2, -3, 6),
           (0.00001, 0, 0), (0, 0, 0.000011))
CASES = [(n, y, bounce, flags) for n in range(len(NORMALS))
         for y in (-9.125, -2.000001, -2, -1.999999, 0, 4.25)
         for bounce in (0, 0.5, 1, 1.25) for flags in (0xffffffff, 0x80ff9120)]


def f32(x):
    return floating(bits(x))


def dot(a, b):
    x, y, z = [f32(i*j) for i, j in zip(a, b)]
    return f32(f32(x+y)+z)


def model(case):
    n, y, bounce, flags = case
    velocity = [3.25, f32(y), -4.75]
    spin = (-1.25, 2.5, -3.0)
    calls = []
    if y > -2:
        return calls, (0, 0, 0), spin, flags & ~0x6f
    if n == 0:
        velocity = [3.25*bounce, -f32(y)*bounce, -4.75*bounce]
    else:
        normal = [-f32(v) for v in NORMALS[n]]
        length = f32(math.sqrt(dot(normal, normal)))
        calls.extend([(PLANE, *map(bits, VERTICES)), (LENGTH, TEMP)])
        if length > f32(0.00001):
            inv = f32(1/length)
            unit = [f32(v*inv) for v in normal]
            amount = 2*dot(unit, velocity)
            calls.extend([(SCALE, TEMP, bits(inv), UNIT), (DOT, UNIT, INCOMING),
                          (SCALE, UNIT, bits(amount), TEMP), (SUB, INCOMING, TEMP, TEMP)])
            reflected = [f32(v-f32(amount*u)) for u, v in zip(unit, velocity)]
            velocity = [f32(v*bounce)*factor for v, factor in zip(reflected, (f32(0.8), 1, f32(0.8)))]
    return calls, velocity, [v*bounce for v in spin], flags


class Contact(CameraRibbonOracle):
    def __init__(self, code, table, case):
        n, y, bounce, flags = case
        memory = dict.fromkeys(range(FRAME-32, STACK+48), 0x5a)
        memory.update(dict.fromkeys(range(OBJECT-8, OBJECT+0x140), 0xa5))
        memory.update(enumerate(table, CONSTANTS))
        memory.update(enumerate(struct.pack('>9h', *VERTICES), TRIANGLE))
        for i, v in enumerate(NORMALS[n] or (0, 0, 0)):
            put(memory, NORMAL+i*4, bits(v))
        put(memory, OBJECT+16, bits(2.5))
        put(memory, OBJECT+20, bits(bounce))
        put(memory, OBJECT+96, flags)
        for i, v in enumerate((3.25, y, -4.75, -1.25, 2.5, -3.0)):
            put(memory, OBJECT+68+i*4, bits(v))
        put(memory, STACK+16, bits(-17.25))
        put(memory, STACK+20, TRIANGLE if n else 0)
        super().__init__(code, memory, entry=ENTRY, args=(OBJECT, bits(2), bits(4), bits(-8)))
        self.events.clear()

    def vector(self, p):
        return [floating(read(self.memory, p+i)) for i in (0, 4, 8)]

    def record_call(self, t):
        assert self.r[29] == FRAME
        count = {PLANE: 9, LENGTH: 1, SCALE: 3, DOT: 2, SUB: 3}[t]
        self.calls.append((t, *self.arguments(count)))

    def hook(self, t):
        result = 0
        if t != PLANE:
            a, b, out = self.arguments(3)
            u = self.vector(a)
            if t == LENGTH:
                result = math.sqrt(dot(u, u))
            elif t == DOT:
                result = dot(u, self.vector(b))
            else:
                if t == SCALE:
                    values = [v*floating(b) for v in u]
                else:
                    values = [v-w for v, w in zip(u, self.vector(b))]
                for i, v in enumerate(values):
                    self.put(out+i*4, bits(v), 4)
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20
        for j in range(4):
            self.put(FRAME+4*j, 0xbad00000+j, 4)
        self.f[0] = bits(result)


class ContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>178I', rom, 0x112cc0))
        cls.table = rom[0x245c20:0x245c2c]

    def test_paths(self):
        visited = set()
        for case in CASES:
            g = Contact(self.code, self.table, case)
            calls, velocity, spin, flags = model(case)
            old = g.memory.copy()
            put(old, OBJECT+60, bits(-14.5))
            put(old, OBJECT+96, flags)
            for i, v in enumerate((*velocity, *spin)):
                put(old, OBJECT+68+4*i, bits(v))
            g.run()
            self.assertEqual(g.r[2], 1)
            self.assertEqual(g.calls, calls, case)
            self.assertEqual({p: b for p, b in g.memory.items() if not FRAME <= p < STACK+16},
                             {p: b for p, b in old.items() if not FRAME <= p < STACK+16}, case)
            visited.update(g.visits)
        self.assertTrue(all(ENTRY+4*j in visited for j in range(178)))

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        start = elf_slot_offset(elf, ENTRY, 720)
        self.assertEqual(list(struct.unpack_from('>178I', elf, start)), self.code)
        start = elf_slot_offset(elf, CONSTANTS, 12)
        self.assertEqual(elf[start:start+12], self.table)
        data, refs = payload(C/'build/src/game/generated_111670.c.o', 'func_150E5810')
        self.assertEqual(len(refs), 18)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E5810']
        self.assertEqual([int(r['offset'], 16) for r in rows], [116, 120, 124, 128])
        start = elf_slot_offset(elf, ENTRY, 720)
        self.assertEqual(elf[start+712:start+720], bytes(8))
        slot = elf_slot_offset(elf, syms['D_80089934']+12, 4)
        self.assertEqual(struct.unpack_from('>I', elf, slot)[0], ENTRY)

    def test_native(self):
        owner = (C/'src/game/translation_units/111670_ground_scatter.c').read_text()
        source = '#include <ultra64.h>\n'
        for name in ('GroundVector111670', 'GroundPlane111670'):
            prefix, _ = owner.split('} '+name+';', 1)
            source += 'typedef struct {'+prefix.rsplit('typedef struct {', 1)[1]+'} '+name+';\n'
        source += """
f32 D_800CC210, D_800CC214, D_800CC218;
void func_15049350(GroundPlane111670);
""" + owner[owner.index('/* Ground contact callback'):]
        source += 'static const f32 normals[][3] = {' + ','.join(
            '{'+','.join(float(v).hex()+'f' for v in (row or (0, 0, 0)))+'}' for row in NORMALS) + '};\n'
        source += 'static const struct {int n; f32 y, bounce; u32 flags, out[7];} cases[] = {\n'
        for case in CASES:
            n, y, bounce, flags = case
            _, velocity, spin, mask = model(case)
            out = [*map(bits, velocity), *map(bits, spin), mask]
            source += '{%d,%sf,%sf,%#x,{%s}},\n' % (
                n, float(y).hex(), float(bounce).hex(), flags, ','.join(map(hex, out)))
        source += """};
const f32 D_800A1160=1.1f, D_800A1164=.00001f, D_800A1168=.8f;
static int n, planes, scaled, error;
static s16 triangle[]={-32768,21,-32,43,-54,65,32767,87,-98};
void func_15049350(GroundPlane111670 p) {
    for(int j=0;j<9;j++) if(p.points[j/3][j%3]!=triangle[j]) error=1;
    planes++;
    D_800CC210=normals[n][0]; D_800CC214=normals[n][1]; D_800CC218=normals[n][2];
}
f32 func_150AD900(GroundVector111670 *a,GroundVector111670 *b) {
    return a->x*b->x+a->y*b->y+a->z*b->z;
}
f32 func_150AD930(GroundVector111670 *a) {return __builtin_sqrtf(func_150AD900(a,a));}
void func_15049148(GroundVector111670 *a,f32 scale,GroundVector111670 *b) {
    b->x=a->x*scale; b->y=a->y*scale; b->z=a->z*scale;
    scaled++;
}
void func_15048F58(GroundVector111670 *a,GroundVector111670 *b,GroundVector111670 *out) {
    out->x=a->x-b->x; out->y=a->y-b->y; out->z=a->z-b->z;
}
static int run(void) {
    for(unsigned i=0;i<sizeof(cases)/sizeof(*cases);i++) {
        GroundContact111670 e={0};
        n=cases[i].n; planes=scaled=0;
        e.radius=2.5f; e.restitution=cases[i].bounce; e.flags=cases[i].flags;
        e.velocity=(GroundVector111670){3.25f,cases[i].y,-4.75f};
        e.spin=(GroundVector111670){-1.25f,2.5f,-3};
        if(func_150E5810(&e,2,4,-8,-17.25f,n?triangle:0)!=1) return 2;
        if(error || planes!=(n && cases[i].y<=-2) ||
           scaled!=(planes && n!=1 && n!=5?2:0)) return 3;
        if(e.position.y!=-14.5f || e.flags!=cases[i].out[6]) return 4;
        for(int j=0;j<6;j++) {
            u32 value;
            __builtin_memcpy(&value, (u8 *)&e+68+4*j, sizeof(value));
            if(value!=cases[i].out[j]) return 10+j;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'contact.c', Path(temp)/'contact'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                cmd = [*native_command(opt), '-fno-math-errno', '-mstackrealign', '-fno-strict-aliasing', str(src), '-o', str(exe)]
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
