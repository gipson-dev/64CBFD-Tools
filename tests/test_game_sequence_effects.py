"""Sequence effect transitions and scale update in func_1507FC2C."""

import csv
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating, signed
from tools.tests import test_game_random_curve_record as curve

ROOT = Path(__file__).resolve().parents[2]
ACTOR, CHILD, SCALE, SEQ = 0x110000, 0x120000, 0x130000, 0x140000
TABLE, DATA, PLAYER, AMOUNTS, SOUND = 0x80086BA0, 0x8009B8B0, 0x800419A0, 0x800418B0, 0x800D18C4
CALLS = (0x1000E7A0, 0x1000E8C4, 0x1000D96C, 0x1000DE1C, 0x100109D0)
TYPES = """typedef unsigned char u8; typedef unsigned short u16;
typedef int s32; typedef unsigned int u32; typedef float f32;
extern u8 *D_80086BA0[];
"""


def cases():
    for previous in range(32):
        for flags in range(32):
            yield previous, flags, 2, (0, 21, 22, 23)[previous % 4], (
                -1, 0, 12345, 32768, 50000)[(previous+flags) % 5]
    for previous in (0, 15, 31, 255):
        yield previous, 0, 0, 23, -1
        yield previous, 255, 2, 23, 8192


def expected(previous, flags, sequence, sound, amount):
    status = 0xA5A0 | (previous & 1)
    scale = bits(-9.)
    if flags & 16 and amount >= 0:
        scale = bits(7.25*(32768-amount)/32768)
    calls = []
    if (previous ^ flags) & 1:
        status ^= 1
    if (previous ^ flags) & 2:
        calls.append((1, 1, 0) if flags & 2 else (2, 1))
    if (previous ^ flags) & 4:
        if flags & 4:
            sound = 21 if sound in (0, 23) else sound+1
            calls.append((3, sound, 0, 0))
        else:
            calls.append((4, sound, 0))
    if previous & 8 and not flags & 8:
        calls.append((5, ACTOR))
    return status, scale, sound, flags, calls


class SequenceOracle(TimelineOracle):
    def __init__(self, case):
        previous, flags, sequence, sound, amount = case
        self.r = [0] + [0xBA000000+i for i in range(1, 32)]
        self.r[4], self.r[29] = ACTOR, self.STACK
        self.before = self.r[:]
        self.memory = {}
        self.f = [0]*32
        self.condition = False
        self.events, self.writes, self.visits = [], [], set()
        self.put(ACTOR+0x31C, CHILD, 4)
        self.put(ACTOR+0x2D0, SCALE, 4)
        self.put(ACTOR+0x2F8, 0xA5A0 | (previous & 1), 2)
        self.put(CHILD+0x5C, sequence, 1)
        self.put(CHILD+0x5D, 3, 1)
        self.put(CHILD+0x5E, previous, 1)
        self.put(TABLE+8, SEQ, 4)
        self.put(SEQ+3, 7, 1)
        self.put(DATA+7*8+6, flags, 1)
        self.put(SCALE+24, bits(7.25), 4)
        self.put(SCALE+8, bits(-9.), 4)
        self.put(PLAYER, 2, 1)
        self.put(AMOUNTS+128, amount, 4)
        self.put(SOUND, sound, 4)

    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        rd, fd, fn = w >> 11 & 31, w >> 6 & 31, w & 63
        if op == 0 and fn == 36:
            self.r[rd] = self.r[rs] & self.r[rt]
        elif op == 0 and fn == 38:
            self.r[rd] = self.r[rs] ^ self.r[rt]
        elif op == 14:
            self.r[rt] = self.r[rs] ^ (w & 65535)
        elif op == 17 and rs == 20 and fn == 32:
            self.f[fd] = bits(signed(self.f[rd]))
        elif op == 17 and rs == 16 and fn == 3:
            self.f[fd] = bits(floating(self.f[rd])/floating(self.f[rt]))
        else:
            super().execute(w)

    def scan(self, code):
        pc = 0
        for _ in range(200):
            self.visits.add(pc)
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5) or (op == 17 and rs == 8):
                taken = (self.r[rs] == self.r[rt]) == (op == 4) if op != 17 else self.condition == bool(rt)
                self.visits.add(pc+1)
                self.execute(code[pc+1])
                pc += 1+(w & 32767)-(w & 32768) if taken else 2
            elif op == 3:
                self.visits.add(pc+1)
                self.r[31] = 0x1507FC2C + (pc+2)*4
                self.execute(code[pc+1])
                index = CALLS.index(0x10000000 | ((w & 0x3FFFFFF) << 2))
                self.events.append((index+1, *self.r[4:4+(2, 1, 3, 2, 1)[index]]))
                for i in (*range(2, 16), 24, 25):
                    self.r[i] = 0xAA000000+i
                pc += 2
            elif w == 0x03E00008:
                self.visits.add(pc+1)
                self.execute(code[pc+1])
                if self.r[16:24] != self.before[16:24] or self.r[28:] != self.before[28:]:
                    raise AssertionError('callee-saved registers changed')
                return (self.get(ACTOR+0x2F8, 2), self.get(SCALE+8, 4), self.get(SOUND, 4),
                        self.get(CHILD+0x5E, 1), self.events)
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('unexpected loop')


class SequenceEffectTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='effect-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        source = (ROOT/'conker/src/game/generated_AC030.c').read_text()
        cls.body = source[source.index('typedef struct struct127 struct127;'):
                          source.index('/* Advance or reset an actor')]
        cls.gold = struct.unpack('>157I', (ROOT/'conker/conker.us.bin').read_bytes()[0xAD0DC:0xAD350])

    def test_exact(self):
        (self.path/'unit.c').write_text(TYPES+self.body)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        data, refs = payload(self.path/'unit.o', 'func_1507FC2C')
        symbols = {'D_%08X' % n: n for n in (TABLE, DATA, PLAYER, AMOUNTS, SOUND)}
        symbols.update({'func_%08X' % n: n for n in CALLS})
        self.assertEqual(len(refs), 17)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.gold)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_1507FC2C' for r in csv.DictReader(f)))

    def test_retail_transitions(self):
        covered = set()
        for case in cases():
            guest = SequenceOracle(case)
            self.assertEqual(guest.scan(self.gold), expected(*case))
            covered.update(guest.visits)
            writes = [(a, n) for a, n in guest.writes if not guest.STACK-72 <= a < guest.STACK+4]
            self.assertTrue(set(writes) <= {(SCALE+8, 4), (ACTOR+0x2F8, 2), (SOUND, 4), (CHILD+0x5E, 1)})
            if case[0] != case[1]:
                self.assertEqual(writes[-1], (CHILD+0x5E, 1))
            else:
                self.assertNotIn((CHILD+0x5E, 1), writes)
        self.assertEqual(covered, set(range(157)))

    def test_native_transitions(self):
        rows = []
        for case in cases():
            status, scale, sound, flags, events = expected(*case)
            calls = 0
            for event in events:
                calls = calls*10 + event[0]
            values = [*case, status, scale, sound, calls]
            rows.append('{' + ','.join(hex(x & 0xffffffff) for x in values) + '}')
        self.fixture = TYPES+self.body+"""
static u32 actor[204], child[32], calls, error;
static f32 scale[7];
static u8 sequence[4];
u8 *D_80086BA0[3], D_8009B8B0[64], D_800419A0;
s32 D_800418B0[48], D_800D18C4;
static const u32 cases[][9] = {
""" + ',\n'.join(rows) + """
};
void func_1000E7A0(u32 a, s32 b) {
    if (a!=1 || b) error=1;
    calls=calls*10+1;
}
void func_1000E8C4(s32 a) {
    if (a!=1) error=1;
    calls=calls*10+2;
}
void func_1000D96C(s32 a, s32 b, s32 c) {
    if (a!=D_800D18C4 || b || c) error=1;
    calls=calls*10+3;
}
void func_1000DE1C(s32 a, s32 b) {
    if (a!=D_800D18C4 || b) error=1;
    calls=calls*10+4;
}
void func_100109D0(struct127 *p) {
    if (p!=(struct127 *)actor) error=1;
    calls=calls*10+5;
}
"""
        self.run_host("""
    u32 i;
    u8 *p=(u8 *)actor, *state=(u8 *)child+0x58;
    *(u8 **)(p+0x31C)=(u8 *)child;
    *(f32 **)(p+0x2D0)=scale;
    scale[6]=7.25f;
    sequence[3]=7;
    D_80086BA0[2]=sequence;
    D_800419A0=2;
    for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++) {
        const u32 *c=cases[i];
        calls=0;
        scale[2]=-9.0f;
        *(u16 *)(p+0x2F8)=0xA5A0|(c[0]&1);
        state[4]=c[2];
        state[5]=3;
        state[6]=c[0];
        D_8009B8B0[62]=c[1];
        D_800D18C4=c[3];
        D_800418B0[32]=c[4];
        func_1507FC2C(p);
        if (*(u16 *)(p+0x2F8)!=c[5] || *(u32 *)&scale[2]!=c[6]) return 1;
        if ((u32)D_800D18C4!=c[7] || state[6]!=c[1]) return 2;
        if (error || calls!=c[8]) return 3;
    }
""")
