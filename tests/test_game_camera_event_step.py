"""Exercise the queued camera event against retail, compact IDO and the padded owner."""

import csv
import itertools
import re
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating, signed
from tools.tests import test_game_random_curve_record as host

C = Path(__file__).resolve().parents[2] / 'conker'
FN = 'func_15096A68'
COMMAND = 0x1512D560
TABLE, VIEW, POINT, ACTOR = 0x800D2DC0, 0x200000, 0x300000, 0x400000
SETUP, BUSY, BACKUP = 0x800C3600, 0x800D2DB4, 0x800D2DB8
SCALE, MODES = 0x800D2E30, 0x800DBFF4
STACK = 0x500000


class EventGuest(TimelineOracle):
    """Only the instructions reached by the two states and the default exit."""

    def __init__(self, case):
        index, state, flags, timer, tick, health, self.mutation = case
        self.ev = TABLE + index * 36
        self.cam = VIEW + (2-index) * 0x9A0
        self.events, self.writes, self.memory = [], [], {}
        self.r, self.f = [0]*32, [0]*32
        self.r[4], self.r[29], self.r[31] = index, STACK, 0x12345678
        for addr, size in [(TABLE, 108), (SETUP, 96), (self.cam, 0x9A0), (ACTOR, 0x600),
                           (BUSY, 12), (MODES, 4), (SCALE, 12)]:
            self.memory.update(dict.fromkeys(range(addr, addr+size), 0))
        for offset, value, width in [(0,state,1), (1,2-index,1), (2,3,1), (4,timer,2),
                                     (12,flags,4), (16,bits(-6.75),4), (32,bits(-15.5),4)]:
            self.put(self.ev + offset, value, width)
        self.put(0x800DBFF0, VIEW, 4)
        self.put(0x800DC020, POINT, 4)
        self.put(0x800BE9A0, tick, 1)
        self.put(self.cam+0x3D0, ACTOR, 4)
        self.put(self.cam+0x2C0, bits(13.5), 4)
        self.put(BACKUP, bits(18.25), 4)
        self.put(BUSY, 9, 4)
        self.put(ACTOR+458, health, 1)
        for base in (ACTOR, ACTOR+0x300):
            self.put(base+7, 73, 1)
            self.put(base+604, 0x12340211 if state == 2 else 0x12340011, 4)
        for i, value in enumerate((-32768, 123, 32767)):
            self.put(POINT+72+i*2, value, 2)
            self.put(POINT+84+i*4, bits(i+0.25), 4)

    def execute(self, w):
        op, rs, rt, rd, fd = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31
        if op == 17 and rs == 20 and w & 63 == 32:
            self.f[fd] = bits(signed(self.f[rd]))
        elif op == 17 and rs == 16 and w & 63 == 13:
            self.f[fd] = int(floating(self.f[rd])) & 0xFFFFFFFF
        elif op == 0 and w & 63 == 36:
            self.r[rd] = self.r[rs] & self.r[rt]
        else:
            super().execute(w)

    def hook(self, target):
        assert target == COMMAND and self.r[4] == self.cam
        cmd = self.r[5]
        assert self.r[6] == (SETUP if cmd == 7 else 0)
        self.events.append((cmd, self.get(BUSY, 4), self.get(self.cam+0x3A4, 4),
                            tuple(self.get(SETUP+i, 4) for i in range(20, 44, 4))))
        if self.mutation and cmd in (6, 7):
            self.put(self.ev+12, self.get(self.ev+12, 4) ^ 1, 4)
            self.put(self.ev+16, bits(10.5), 4)
            self.put(self.cam+0x3D0, ACTOR+0x300, 4)
            self.put(BACKUP, bits(11.5), 4)
        for i in (2, 3, *range(4,16), 24, 25):
            self.r[i] = 0xDEAD0000+i
        self.f[:20] = [0xDEADBEEF]*20

    def run_code(self, code):
        pc = 0
        for _ in range(180):
            assert 0 <= pc < len(code)
            w = code[pc]
            op, a, b = w >> 26, self.r[w >> 21 & 31], self.r[w >> 16 & 31]
            if op in (4, 5, 21, 23):
                take = signed(a) > 0 if op == 23 else (a == b) == (op == 4)
                if take or op < 20:
                    self.execute(code[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if take else 2
            elif op == 3:
                self.r[31] = 0x15096A68 + 4*(pc+2)
                self.execute(code[pc+1])
                self.hook(0x10000000 | (w & 0x3FFFFFF) << 2)
                pc += 2
            elif w == 0x03E00008:
                self.execute(code[pc+1])
                assert self.r[31] == 0x12345678 and self.r[29] == STACK
                return (self.r[2], self.events,
                        {k:v for k,v in self.memory.items() if not STACK-48 <= k < STACK+4},
                        [(k,v) for k,v in self.writes if not STACK-48 <= k < STACK+4])
            else:
                self.execute(w)
                pc += 1
        raise AssertionError("camera event did not return")


TYPES = """
typedef unsigned char u8;
typedef short s16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
typedef struct { f32 x,y,z; } struct17;
typedef struct {
    u8 pad[7],unk7,block[0x1CA-8],health,rest[0x25C-0x1CB];
    s32 unk25C;
} struct127;
"""

FIXTURE = """
CameraShiftC3E20 cameras[3], *D_800DBFF0 = cameras;
CameraQueryPoint points[4], *D_800DC020 = points;
CameraEventC3E20 D_800D2DC0[3];
CameraEventSetupC3E20 D_800C3600;
struct127 actors[2];
s32 D_800D2E30[3], D_800D2DB4;
u8 D_800DBFF4[3], D_800BE9A0;
f32 D_800D2DB8;
static int indexNow, mutate, calls, bad;
typedef char Check[(sizeof(cameras[0])==0x9A0 && sizeof(points[0])==24 &&
                    sizeof(D_800D2DC0)==108 && sizeof(D_800C3600)==96) ? 1 : -1];
void func_1512D560(u8 *p, s32 command, void *arg) {
    CameraShiftC3E20 *cam = &cameras[2-indexNow];
    CameraEventC3E20 *ev = &D_800D2DC0[indexNow];
    if (p != (u8 *)cam || arg != (command==7 ? &D_800C3600 : 0)) bad = 1;
    if (command==6) {
        if (cam->value3A4 != -15.5f || D_800D2DB4!=9) bad = 1;
    } else if (D_800D2DB4!=1 || D_800DBFF4[2-indexNow]!=3 ||
               D_800C3600.active!=1 || D_800C3600.word04 || D_800C3600.zero08 ||
               D_800C3600.x!=-32768 || D_800C3600.y!=123 || D_800C3600.z!=32767 ||
               D_800C3600.value20!=2.25f || D_800C3600.value24!=0.25f ||
               D_800C3600.value28!=1.25f) bad = 1;
    calls = calls*10+command;
    if (mutate && command!=5) {
        ev->flags ^= 1;
        ev->scale = 10.5f;
        cam->actor = &actors[1];
        D_800D2DB8 = 11.5f;
    }
}
static u32 word(f32 f) { union {f32 f; u32 u;} x; x.f=f; return x.u; }
"""


class CameraEventTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.path = Path(temp.name)
        src = (C/'src/game/generated_C3E20.c').read_text()
        header = src[src.index('/* Both vectors'):src.index('s32 func_15096A68(s32);')]
        body = re.search(r's32 func_15096A68\(s32 index\) \{.*?\n\}', src, re.S).group()
        cls.fixture = TYPES + header + body + '\n' + FIXTURE
        (cls.path/'u.c').write_text(TYPES + header + body + '\n')
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(C.parent/'ido/ido5.3_recomp/cc'), *args.split()], cwd=cls.path, check=True)
        cls.retail = list(struct.unpack('>168I', (C/'conker.us.bin').read_bytes()[0xC3F18:0xC41B8]))
        bindings = {n:int(n[2:], 16) for n in set(re.findall(r'D_[0-9A-F]{8}', header))}
        bindings['func_1512D560'] = COMMAND
        elf = (C/'build/conker.us.elf').read_bytes()
        offset = elf_slot_offset(elf, 0x15096A68, 672)
        assert list(struct.unpack_from('>168I', elf, offset)) == cls.retail
        cls.programs = []
        cls.objects = []
        for obj in (cls.path/'u.o', C/'build/src/game/generated_C3E20.c.o'):
            raw, refs = payload(obj, FN)
            assert len(refs) == 29
            cls.objects.append((raw, refs))
            cls.programs.append(list(bound_blob(raw, refs, bindings)))

    def test_event_lifetime(self):
        raw, padded = self.programs
        self.assertEqual(len(raw), 168)
        self.assertEqual(padded, self.retail)
        # Only the point index, stride and base register assignments differ.
        changed = [23, 34, 39, 42, 44, 45, 48]
        self.assertEqual([i for i in range(168) if raw[i] != self.retail[i]], changed)
        self.assertEqual(raw[102], 0)  # MFC1 interlock
        self.assertEqual(raw[105:107], [0x1000003A, 0x24020001])
        (code, refs), (output, bindings) = self.objects
        self.assertEqual(refs, bindings)
        with (C/'retail_word_patches.us.csv').open() as table:
            rows = [row for row in csv.DictReader(table) if row['function'] == FN]
        self.assertEqual([int(row['offset'], 0) for row in rows], [4*i for i in changed])
        for i, row in zip(changed, rows):
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'] or row['insert_after_relocations'])
            reloc = ';'.join(f'{kind}:{name}' for kind, name in refs.get(4*i, [])) or '-'
            for key, data in [('expected', code), ('replacement', output)]:
                self.assertEqual(int(row[key], 0), struct.unpack_from('>I', data, 4*i)[0])
                self.assertEqual(row[key + '_relocations'], reloc)
        lines = ['static const u32 cases[][21] = {']
        states = [(0,7,1,1), (255,9,2,1), (1,12,1,1), (2,17,3,1), (2,3,3,1),
                  (2,2,3,1), (2,9,0,0), (2,-32768,255,1), (2,0,0,1)]
        for i, flags, mutate, (state, timer, tick, health) in itertools.product(
                range(3), (0,1,2,3,0x80000000), (0,1), states):
            case = (i, state, flags, timer, tick, health, mutate)
            vm = EventGuest(case)
            expected = vm.run_code(self.retail)
            for program in self.programs:
                self.assertEqual(EventGuest(case).run_code(program), expected, case)
            calls = int(''.join(str(e[0]) for e in vm.events) or '0')
            fields = [(vm.ev,1), (vm.ev+4,2), (BUSY,4), (BACKUP,4), (MODES+2-i,1),
                      (SCALE+4*i,4), (vm.cam+0x2C0,4), (vm.cam+0x3A4,4),
                      (ACTOR+7,1), (ACTOR+604,4), (ACTOR+0x307,1), (ACTOR+0x300+604,4)]
            row = [*case, expected[0], calls, *(vm.get(a,n) for a,n in fields)]
            lines.append('{' + ','.join(str(x & 0xFFFFFFFF)+'u' for x in row) + '},')
        lines.append("""
        };
        for (int k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
            const u32 *t=cases[k];
            int i=indexNow=t[0], v=2-i;
            CameraShiftC3E20 *cam=&cameras[v];
            CameraEventC3E20 *ev=&D_800D2DC0[i];
            ev->state=t[1]; ev->view=v; ev->point=3; ev->timer=t[3]; ev->flags=t[2];
            ev->scale=-6.75f; ev->restore=-15.5f;
            cam->actor=actors; cam->value2C0=13.5f; cam->value3A4=0;
            for (int j=0;j<2;j++) {
                actors[j].unk7=73; actors[j].health=t[5];
                actors[j].unk25C=t[1]==2 ? 0x12340211 : 0x12340011;
            }
            points[3].x=-32768; points[3].y=123; points[3].z=32767;
            points[3].value0C=0.25f; points[3].value10=1.25f; points[3].value14=2.25f;
            D_800BE9A0=t[4]; D_800DBFF4[v]=0; D_800D2E30[i]=0;
            D_800D2DB4=9; D_800D2DB8=18.25f; mutate=t[6]; calls=0;
            D_800C3600.active=0; D_800C3600.word04=3; D_800C3600.zero08=4;
            u32 result=func_15096A68(i);
            u32 got[]={result,calls,ev->state,(unsigned short)ev->timer,D_800D2DB4,
                       word(D_800D2DB8),D_800DBFF4[v],D_800D2E30[i],word(cam->value2C0),
                       word(cam->value3A4),actors[0].unk7,actors[0].unk25C,
                       actors[1].unk7,actors[1].unk25C};
            if (bad) return 1;
            for (int j=0;j<14;j++) if (got[j]!=t[7+j]) return 2+j;
        }
        """)
        self.run_host('\n'.join(lines))
