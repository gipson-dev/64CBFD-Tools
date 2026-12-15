"""Exercise the two-endpoint motion callback through the retail record dispatcher."""

import csv
import hashlib
import json
import random
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as host
from tools.tests.game_animation_timeline_oracle import bits, floating, signed
from tools.tests.test_game_look_at_match import MatrixGuest

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN = 'func_1519C26C'
ENTRY, TABLE, RECORD = 0x1519C26C, 0x80089CB8, 0x200000
STEP, RECIP, COUNT = 0x800BE9A4, 0x800BE9A8, 0x800BE9E4
TYPES = """typedef float f32;
typedef unsigned char u8;
typedef int s32;
typedef unsigned int u32;
typedef struct { f32 unk0, unk4, unk8; } struct17;
extern f32 D_800BE9A4;
extern s32 D_800BE9E4;
"""


def single(value):
    return floating(bits(value))


def samples():
    rng = random.Random(ENTRY)
    for ticks in (-7, -1, 0, 1, 2, 3, 4, 7, 16, 31):
        for dt, inv in ((0., 0.), (1., 1.), (single(1/3), 3.), (-.625, 1.125)):
            for left, right in ((0., 1.), (1., 0.), (.5, -.75), (-1., 1.), (single(.918), single(.851))):
                values = [single(rng.uniform(-20, 20)) for _ in range(13)] + [left, right]
                result = values[:]
                for i, start in enumerate(values[6:12]):
                    end = start
                    if i % 3 == 1:
                        end = single(end + single(values[12]*dt))
                    for _ in range(ticks):
                        end = single(end * values[13 + i//3])
                    result[i+6] = end
                    change = single(single(end-start)*inv)
                    delta = single(single(start*dt) + single(single(.5*change)*single(dt*dt)))
                    result[i] = single(values[i]+delta)
                yield ticks, dt, inv, values, result


class SegmentGuest(MatrixGuest):
    def dispatch(self, caller, body, ticks, dt, inv, values, pending):
        self.memory.update(dict.fromkeys(range(RECORD, RECORD+0x140), 0xA5))
        self.put(RECORD+0x70, 31, 1)
        self.put(TABLE+31*4, ENTRY, 4)
        self.put(COUNT, ticks, 4)
        self.put(STEP, bits(dt), 4)
        self.put(RECIP, bits(inv), 4)
        for i, value in enumerate(values):
            self.put(RECORD+(0x34+i*4 if i<6 else 0x110+(i-6)*4), bits(value), 4)
        self.r[4], self.r[7] = RECORD, pending
        self.r[2] = self.get(RECORD+0x70, 1)
        # The nonzero callback skips the annulled second-index load.
        assert caller[1:3] == (0x5040000D, 0x90820071) and self.r[2] != 0
        for i in (0, 3, 4, 5, 6, 7):
            self.execute(caller[i])
        assert caller[8:10] == (0x0320F809, 0) and self.r[25] == ENTRY
        self.r[31] = 0x1513D060
        before = self.r[:]
        pc = 0
        for _ in range(1200):
            self.visits.add(pc)
            w = body[pc]
            op, rs = w >> 26, (w >> 21) & 31
            if op in (6, 7):
                taken = (signed(self.r[rs]) <= 0) == (op == 6)
                self.visits.add(pc+1)
                self.execute(body[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if taken else 2
            elif w == 0x03E00008:
                self.visits.add(pc+1)
                self.execute(body[pc+1])
                break
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('callback did not return')
        assert self.r[16:24] == before[16:24] and self.r[28:] == before[28:]
        assert self.f[20:] == self.saved and self.r[2] == 1
        assert caller[10:] == (0x8FA40020, 0x14400002, 0x83A7001B, 0x24070001)
        self.execute(caller[10])
        self.r[7] = self.get(self.STACK+0x1B, 1)
        if not self.r[2]:
            self.execute(caller[13])
        assert self.r[4] == RECORD and self.r[7] == pending
        assert all(self.STACK-88 <= addr < self.STACK+36 or
                   RECORD+0x34 <= addr < RECORD+0x4C or RECORD+0x110 <= addr < RECORD+0x128
                   for addr, size in self.writes)
        return [self.get(RECORD+i,4) for i in (*range(0x34,0x4C,4), *range(0x110,0x134,4))]


class SegmentMotionTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        cls.source = (C/'src/game/generated_1C2C60.c').read_text()
        cls.fragment = cls.source[cls.source.index('extern f32 D_800BE9A8;'):
                                  cls.source.index('s32 func_1519C4E4(')]
        cls.fixture = TYPES + cls.fragment + """
s32 D_800BE9E4;
f32 D_800BE9A4, D_800BE9A8;
static u32 record[80];
static f32 real(u32 u) { union { u32 u; f32 f; } x; x.u=u; return x.f; }
"""
        rom = (C/'conker.us.bin').read_bytes()
        assert struct.unpack_from('>I', rom, 0x22E7F4)[0] == ENTRY
        cls.caller = struct.unpack_from('>14I', rom, 0x16A4E8)
        cls.gold = struct.unpack_from('>158I', rom, 0x1C971C)

    def test_direct_owner(self):
        (self.path/'u.c').write_text(TYPES+self.fragment)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        syms = dict(D_800BE9A4=STEP, D_800BE9A8=RECIP, D_800BE9E4=COUNT)
        for obj in (self.path/'u.o', C/'build/src/game/generated_1C2C60.c.o'):
            data, refs = payload(obj, FN)
            self.assertEqual(len(refs), 6)
            self.assertEqual(tuple(bound_blob(data, refs, syms)), self.gold)
        with (C/'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(row['function']==FN for row in csv.DictReader(f)))
        profile = json.loads((ROOT/'tools/experiments/game_particle_ring_state_15199a10_owner.json').read_text())
        self.assertEqual(profile['source_SHA256'], hashlib.sha256(self.source.encode()).hexdigest())
        self.assertEqual(len(profile['raw_owner_functions']), 69)
        self.assertEqual(profile['raw_owner_functions'][FN]['size'], 632)

    def test_dispatch_and_integration(self):
        visited = set()
        rows = ['static const u32 cases[][33] = {']
        for ticks, dt, inv, values, result in samples():
            for pending in (0, 1):
                vm = SegmentGuest([0.,0.,0.])
                out = vm.dispatch(self.caller, self.gold, ticks, dt, inv, values, pending)
                self.assertEqual(out, list(map(bits, result)))
                visited.update(vm.visits)
            words = [ticks & 0xFFFFFFFF, *map(bits, [dt,inv]+values+result)]
            rows.append('{' + ','.join(hex(x) for x in words) + '},')
        self.assertEqual(visited, set(range(158)))
        rows.append("""
        };
        for (unsigned i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
            const u32 *c=cases[i];
            D_800BE9E4=(s32)c[0]; D_800BE9A4=real(c[1]); D_800BE9A8=real(c[2]);
            for (int j=0;j<80;j++) record[j]=0xA5A5A5A5;
            for (int j=0;j<15;j++) record[j<6?13+j:68+j-6]=c[3+j];
            if (func_1519C26C((u8 *)record)!=1) return 1;
            for (int j=0;j<80;j++) {
                u32 want=0xA5A5A5A5;
                if (j>=13 && j<19) want=c[18+j-13];
                if (j>=68 && j<77) want=c[24+j-68];
                if (record[j]!=want) return 2;
            }
        }
        """)
        self.run_host('\n'.join(rows))
