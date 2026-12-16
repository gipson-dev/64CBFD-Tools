"""Check the follow-up effect descriptor against retail and its linked C body."""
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
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START
from tools.tests.test_game_record_ground_effect import rem

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, CONSTANTS = 0x150e5558, 0x800a1140
CLEAR, ANGLE, RNG, SAMPLE, SEND = 0x100226f0, 0x150484a0, 0x151ef610, 0x150ada68, 0x15132a4c
FRAME = STACK-176
PACKET = FRAME+52
XYZ = (-111.875, 33.25, 123.5)
DIRECTIONS = ((0.75, 1.0, -0.5), (-0.5, 0.75, 0.25), (-1.0, 0.0, -0.0),
              (0.0, -0.0, 0.5), (-0.25, -0.5, 0.0))
SAMPLES = (0.25, 0.125, 0.875, 0.0)
CASES = [(k, m, d, r) for k in (4, 5, 9) for m in (0, 1, 2)
         for d in range(len(DIRECTIONS)) for r in (-61, -1, 0, 59, 60, 0x7fffffff)]
MASK = 0xffffffff


def f32(x):
    return floating(bits(x))


def model(table, case):
    kind, mode, index, roll = case
    dx, dy, dz = DIRECTIONS[index]
    xy, xz, size, a, b, c, gravity, span = struct.unpack('>8f', table)
    events = [(CLEAR, PACKET, 124)]

    def angle(component, factor):
        if not component:
            return 90
        events.append((ANGLE, bits(dx), bits(component)))
        return f32((dx-component)*factor)

    pitch = angle(dy, xy)
    yaw = angle(dz, xz)
    events.extend([(RNG,)]+[(SAMPLE,)]*4)
    scale, style = {4: (a, 6), 9: (b, 8), 5: (c, 7)}[kind]
    speed = f32(f32(SAMPLES[0]*span)+1.5)
    data = bytearray(124)
    struct.pack_into('>20fIhh', data, 0, 1, scale, size, size, 0, yaw, pitch, 1, 1, 1,
                     *XYZ, speed*dx, -speed*dy, speed*dz, -2.25, -3, 2.25, gravity,
                     0x29e9, 60+rem(roll, 60), style)
    data[96:100] = bytes((255, 1, 0, 3))
    data[106] = 2
    struct.pack_into('>hh', data, 114, 32, 7)
    events.append((SEND, PACKET, 3, 255, 0, 255, 0, bytes(data)))
    return events


class Followup(CameraRibbonOracle):
    def __init__(self, code, table, case):
        kind, mode, index, self.roll = case
        dx, dy, dz = DIRECTIONS[index]
        memory = dict.fromkeys(range(STACK-208, STACK+96), 0x5a)
        memory.update(enumerate(table, CONSTANTS))
        for i, v in enumerate((bits(dy), bits(dz), kind, mode)):
            put(memory, STACK+16+4*i, v)
        super().__init__(code, memory, entry=ENTRY, args=(0, 0, bits(XYZ[2]), bits(dx)))
        self.f[12], self.f[14] = map(bits, XYZ[:2])
        self.samples = iter(SAMPLES)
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
        args = list(self.arguments({CLEAR: 2, ANGLE: 0, RNG: 0, SAMPLE: 0, SEND: 6}[t]))
        if t == ANGLE:
            args = [self.f[12], self.f[14]]
        elif t == SEND:
            args.append(bytes(self.memory[PACKET+i] for i in range(124)))
        self.calls.append((t, *args))

    def hook(self, t):
        result = 0
        if t == CLEAR:
            for i in range(124):
                self.put(PACKET+i, 0, 1)
        elif t == ANGLE:
            result = floating(self.f[12])-floating(self.f[14])
        elif t == SAMPLE:
            result = next(self.samples)
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20
        for j in range(4):
            self.put(FRAME+4*j, 0xbad00000+j, 4)
        self.r[2] = (self.roll if t == RNG else 0xbad) & MASK
        self.f[0] = bits(result)


class FollowupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>174I', rom, 0x112a08))
        cls.table = rom[0x245c00:0x245c20]

    def test_paths(self):
        visited = set()
        for case in CASES:
            g = Followup(self.code, self.table, case)
            old = g.memory.copy()
            g.run()
            self.assertEqual(g.calls, model(self.table, case), case)
            self.assertEqual({p: b for p, b in g.memory.items() if not FRAME <= p < STACK+16},
                             {p: b for p, b in old.items() if not FRAME <= p < STACK+16})
            visited.update(g.visits)
        self.assertEqual([j for j in range(174) if ENTRY+j*4 not in visited], [24, 43])

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        start = elf_slot_offset(elf, ENTRY, 696)
        self.assertEqual(list(struct.unpack_from('>174I', elf, start)), self.code)
        start = elf_slot_offset(elf, CONSTANTS, 32)
        self.assertEqual(elf[start:start+32], self.table)
        data, refs = payload(C/'build/src/game/generated_111670.c.o', 'func_150E5558')
        self.assertEqual(len(refs), 25)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E5558']
        self.assertEqual(rows, [])

    def test_native(self):
        owner = (C/'src/game/translation_units/111670_ground_scatter.c').read_text()
        source = """#include <ultra64.h>
s32 func_151EF610(void);
f32 func_150ADA68(void);
""" + owner[owner.index('/* Ground follow-up'):owner.index('/* Ground contact callback')]
        for i, value in enumerate(struct.unpack('>8f', self.table)):
            source += 'const f32 D_800A11%02X = %sf;\n' % (64+4*i, value.hex())
        source += 'static const int cases[][4] = {' + ','.join(
            '{'+','.join(map(str, row))+'}' for row in CASES) + '};\n'
        source += 'static const f32 directions[][3] = {' + ','.join(
            '{'+','.join(v.hex()+'f' for v in row)+'}' for row in DIRECTIONS) + '};\n'
        # The native harness runs little-endian. Swap fields individually and retain padding.
        source += 'static const u8 expected[][124] = {\n'
        for case in CASES:
            data = bytearray(model(self.table, case)[-1][-1])
            for offset in (*range(0, 84, 4), 92, 108):
                data[offset:offset+4] = data[offset:offset+4][::-1]
            for offset in (84, 86, 114, 116):
                data[offset:offset+2] = data[offset:offset+2][::-1]
            source += '{'+','.join(map(str, data))+'},\n'
        source += """};
typedef char Size[sizeof(GroundFollowup111670)==124 ? 1 : -1];
static unsigned current;
static int sent, samples, draws, angles, cleared, error;
void bzero(void *p, int size) {
    if(size!=124) error=1;
    for(int i=0;i<size;i++) ((u8 *)p)[i]=0;
    cleared++;
}
s32 func_151EF610(void) {
    draws++;
    return cases[current][3];
}
f32 func_150ADA68(void) {
    static const f32 values[]={.25f,.125f,.875f,0};
    if(draws!=1 || samples>=4) { error=2; return 0; }
    return values[samples++];
}
f32 func_150484A0(f32 x, f32 y) {
    if(!y || cleared!=1 || draws) error=3;
    angles++;
    return x-y;
}
void *func_15132A4C(void *p, s32 a, s32 b, s32 c, u8 d, s32 e) {
    if(a!=3 || b!=255 || c || d!=255 || e || samples!=4) error=4;
    for(int i=0;i<124;i++) if(((u8 *)p)[i]!=expected[current][i]) error=10+i;
    sent++;
    return current%2?p:0;
}
static int run(void) {
    for(current=0;current<sizeof(cases)/sizeof(*cases);current++) {
        const int *t=cases[current];
        const f32 *v=directions[t[2]];
        sent=samples=draws=angles=cleared=0;
        func_150E5558(-111.875f,33.25f,123.5f,v[0],v[1],v[2],t[0],t[1]);
        if(error) return error;
        if(sent!=1 || cleared!=1 || draws!=1 || angles!=!!v[1]+!!v[2]) return 5;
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
