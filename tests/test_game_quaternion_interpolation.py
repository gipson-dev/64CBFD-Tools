"""Check the quaternion blend's two thresholds, helper ABI and aliased outputs."""

import csv
import itertools
import math
import re
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as host
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_look_at_match import MatrixGuest

C = Path(__file__).resolve().parents[2] / 'conker'
ANGLE, SINE = 0x15048360, 0x15047D60
LOW, HIGH = 0x80099094, 0x80099098
LEFT, RIGHT, OUT = 0x100000, 0x200000, 0x300000


class BlendGuest(MatrixGuest):
    """Reuse the single-precision operations and model the four call sites."""

    def __init__(self, left, right, factor, out, limits):
        super().__init__([0., 0., 0.])
        self.r[4:8] = [LEFT, RIGHT, bits(factor), out]
        self.out = out
        for addr, values in [(LEFT, left), (RIGHT, right), (LOW, limits)]:
            for i, value in enumerate(values):
                self.put(addr+4*i, bits(value), 4)

    def call(self, target):
        assert target in (ANGLE, SINE)
        arg = self.f[12]
        value = (math.acos if target == ANGLE else math.sin)(floating(arg))
        self.events.append((target, arg, bits(value)))
        self.f[:20] = [bits(-99.)]*20
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xDEAD0000+i
        self.f[0] = bits(value)

    def blend(self, code):
        pc = 0
        for _ in range(180):
            self.visits.add(pc)
            w = code[pc]
            op = w >> 16
            if op in (0x1000, 0x4500, 0x4502):
                take = op == 0x1000 or not self.condition
                if take or op != 0x4502:
                    self.visits.add(pc+1)
                    self.execute(code[pc+1])
                pc += 1 + (w & 65535) if take else 2
            elif w >> 26 == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if w >> 26 == 3:
                    self.r[31] = 0x15049EDC + 4*(pc+2)
                self.execute(code[pc+1])
                if w == 0x03E00008:
                    assert self.r[29:] == self.before[29:] and self.f[20:] == self.saved
                    stores = [(a,n) for a,n in self.writes if not self.STACK-48 <= a < self.STACK+16]
                    assert stores == [(self.out+4*i,4) for i in range(4)]
                    return [self.get(self.out+4*i,4) for i in range(4)]
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('missing return')


PREFIX = """
typedef float f32;
typedef unsigned int u32;
typedef union { u32 u; f32 f; } Word;
static f32 real(u32 u) { Word x; x.u=u; return x.f; }
static u32 word(f32 f) { Word x; x.f=f; return x.u; }
f32 D_80099094, D_80099098;
static const u32 *trace;
static int count, bad;
static f32 helper(u32 target, f32 f) {
    if (count>=4 || trace[0]!=target || trace[1]!=word(f)) { bad=1; return 1; }
    count++;
    trace+=3;
    return real(trace[-1]);
}
f32 func_15048360(f32 f) { return helper(0x15048360, f); }
f32 sinf(f32 f) { return helper(0x15047D60, f); }
"""


class QuaternionInterpolationTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.path = Path(temp.name)
        source = (C/'src/game/generated_770F0.c').read_text()
        cls.body = re.search(r'void func_15049EDC\([^;{}]*\) \{.*?\n\}', source, re.S).group()
        cls.fixture = PREFIX + cls.body + '\n'
        rom = (C/'conker.us.bin').read_bytes()
        cls.limits = struct.unpack('>2f', rom[0x23DB54:0x23DB5C])
        cls.words = tuple(struct.unpack('>153I', rom[0x7738C:0x775F0]))

    def test_direct_match(self):
        unit = """typedef float f32;
extern f32 D_80099094, D_80099098;
f32 func_15048360(f32);
f32 sinf(f32);
"""
        (self.path/'u.c').write_text(unit + self.body + '\n')
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(C.parent/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        bindings = dict(func_15048360=ANGLE, sinf=SINE, D_80099094=LOW, D_80099098=HIGH)
        for obj in (self.path/'u.o', C/'build/src/game/generated_770F0.c.o'):
            raw, refs = payload(obj, 'func_15049EDC')
            self.assertEqual(len(refs), 8)
            self.assertEqual(tuple(bound_blob(raw, refs, bindings)), self.words)
        with (C/'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function']=='func_15049EDC' for r in csv.DictReader(f)))

    def test_three_paths(self):
        self.assertEqual(tuple(map(bits,self.limits)), (0xBF7FFF58,0x3F7FFF58))
        dots = [floating(bits(limit)+offset) for limit in self.limits for offset in (-1,0,1)]
        pairs = [((1.,0.,0.,0.), (d,.125,-.25,.5)) for d in dots+[-1.,0.,1.]]
        pairs += [((.7,-.6,.4,.15),(.22,.14,-.18,.8)),
                  ((.5,.5,.5,.5),(.5,.5,.5,.5)), ((-.5,-.5,-.5,-.5),(.5,.5,.5,.5))]
        aliases = (OUT,LEFT,RIGHT)
        visited = set()
        lines = ['static const u32 cases[][27] = {']
        for (left,right), t, out in itertools.product(pairs,(-.25,0.,.125,.5,1.,1.25),aliases):
            vm = BlendGuest(left,right,t,out,self.limits)
            result = vm.blend(self.words)
            visited.update(vm.visits)
            if vm.events:
                self.assertEqual([h for h,_,_ in vm.events], [ANGLE,SINE,SINE,SINE])
            row = [*map(bits,(*left,*right,t)), aliases.index(out), *result, len(vm.events)]
            row.extend(v for call in vm.events for v in call)
            lines.append('{' + ','.join(str(x)+'u' for x in row) + '},')
        # BC1FL executes the copy at 61 and jumps to 123. The other path
        # exits via the unconditional branch at 120, bypassing word 122.
        self.assertEqual(self.words[60], 0x4502003E)
        self.assertEqual(self.words[61], self.words[122])
        self.assertEqual(self.words[120], 0x1000001D)
        self.assertEqual(visited, set(range(153)) - {122})
        lines.append("""
        };
        D_80099094=real(0xBF7FFF58); D_80099098=real(0x3F7FFF58);
        for (unsigned i=0; i<sizeof(cases)/sizeof(cases[0]); i++) {
            const u32 *r=cases[i];
            f32 left[4],right[4],out[4];
            f32 *target=r[9]==1 ? left : r[9]==2 ? right : out;
            for (int k=0;k<4;k++) { left[k]=real(r[k]); right[k]=real(r[k+4]); out[k]=17; }
            trace=r+15; count=0;
            func_15049EDC(left,right,real(r[8]),target);
            if (bad || (u32)count!=r[14]) return 1;
            for (int k=0;k<4;k++) {
                if (word(target[k])!=r[10+k]) return 2;
                if (target!=left && word(left[k])!=r[k]) return 3;
                if (target!=right && word(right[k])!=r[k+4]) return 4;
            }
        }
        """)
        self.run_host('\n'.join(lines))
