"""Four-port Rumble Pak probing, pulse timing and transition checks."""
import random
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x1501C1B0
PROBE, START_MOTOR, STOP = 0x100057E0, 0x100056A0, 0x10005570
FLAGS = (0x800BE938, 0x800BEAC0, 0x800BEAC1, 0x800BEAC2, 0x800BEAC3, 0x800E0A00)
PORT = (0x800BE93C, 0x800BE940, 0x800BE944, 0x800BE948,
        0x800BE950, 0x800BE960, 0x800BE970, 0x800BE980)


def fixtures():
    rng = random.Random(ENTRY)
    for k in range(128):
        flags = [k % 2] + [int(k % 16 == j) for j in range(2, 7)]
        ports = []
        for i in range(4):
            state = [rng.choice([0, 1, 1, 2]), rng.randrange(2), rng.randrange(2), rng.randrange(2)]
            timing = [rng.randrange(12)/4, 1., 1., 2.]
            if k < 2:
                state = [1, 0, 1, i % 2]
                timing[0] = [0., .5, 1.5, 2.][i]
            ports.append(state + list(map(bits, timing)))
        yield flags, ports, bits((.5, .5, 0., 6.25)[k % 4]), rng.randrange(16) if k > 1 else 0


class MotorGuest(TriangleOracle):
    def record_call(self, target):
        action = (PROBE, START_MOTOR, STOP).index(target)
        pfs = self.r[5] if target == PROBE else self.r[4]
        i, remainder = divmod(pfs - 0x800BE760, 104)
        assert not remainder and 0 <= i < 4
        if target == PROBE:
            assert self.r[4] == 0x800BE900 and self.r[6] == i
        self.calls.append(4*action+i)

    def hook(self, target):
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xAF000000+j
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2] = (self.failures >> (self.calls[-1] % 4)) & 1


def run_guest(words, row, phase=0):
    flags, ports, tick, failures = row
    memory = dict.fromkeys(range(STACK-80, STACK+24), 173)
    memory.update(dict.fromkeys(range(0x800BE938, 0x800BE9A8), 173))
    memory.update(zip(FLAGS, flags))
    vm = MotorGuest(words, memory, phase=phase, entry=ENTRY, arguments=())
    vm.failures = failures
    vm.put(0x800BE9A4, tick, 4)
    for i, port in enumerate(ports):
        for j, value in enumerate(port):
            size = 1 if j < 4 else 4
            vm.put(PORT[j]+i*size, value, size)
    vm.events.clear()
    vm.run()
    result = [[vm.get(addr+i*size, size) for addr, size in zip(PORT, (1,)*4+(4,)*4)] for i in range(4)]
    assert [vm.get(a, 1) for a in FLAGS] == [0, *flags[1:4], 0, 0]
    assert vm.get(0x800BE9A4, 4) == tick
    return result, vm.calls, vm.visits



class MotorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for addr, size in ((ENTRY, 908), (0x1501905C, 212), (STOP, 304),
                           (START_MOTOR, 320), (PROBE, 360)):
            off = addr - 0x15000000 + 0x2D4B0 if addr >= 0x15000000 else addr - 0x10000000
            pos = elf_slot_offset(elf, addr, size)
            assert elf[pos:pos+size] == rom[off:off+size]
        cls.words = struct.unpack_from(">227I", rom, 0x49660)
        src = (c / "src/game/generated_48FD0.c").read_text()
        cls.fragment = src[src.index("extern OSMesgQueue D_800BE900;"):src.index("void func_1501C53C")]

    def test_paths(self):
        seen = set()
        for n, row in enumerate(fixtures()):
            ports, calls, visits = run_guest(self.words, row, 8*(n % 2))
            seen.update(visits)
            if n == 0:
                self.assertEqual(calls, [4, 9])
                self.assertEqual([floating(p[4]) for p in ports], [.5, 1., 2., .5])
        # Three copies after unconditional branches have no incoming branch.
        missing = {0x1501C2C0, 0x1501C3A8, 0x1501C4B0}
        self.assertEqual(set(range(ENTRY, ENTRY+908, 4)) - seen, missing)
        for pc in missing:
            self.assertEqual(self.words[(pc-ENTRY)//4-2] >> 16, 0x1000)
        for i, w in enumerate(self.words):
            if w >> 26 in (4, 5, 20, 21) or w >> 21 == 0x228:
                disp = (w & 65535) - (65536 if w & 32768 else 0)
                self.assertNotIn(ENTRY + 4*(i+1+disp), missing)

    def test_native(self):
        rows = []
        for row in fixtures():
            result, calls, _ = run_guest(self.words, row)
            assert len(calls) <= 16
            rows.append((*row, result, len(calls), calls + [0]*(16-len(calls))))
        source = '#include <ultra64.h>\n#include "structs.h"\nextern u8 D_800BE93C[];\n' + self.fragment + """
OSMesgQueue D_800BE900;
struct156 D_800BE760[4];
u8 D_800BE938, D_800BE93C[4], D_800BE940[4], D_800BE944[4], D_800BE948[4];
f32 D_800BE950[4], D_800BE960[4], D_800BE970[4], D_800BE980[4], D_800BE9A4;
u8 D_800BEAC0, D_800BEAC1, D_800BEAC2, D_800BEAC3, D_800E0A00;
static u8 *flags[]={&D_800BE938,&D_800BEAC0,&D_800BEAC1,&D_800BEAC2,&D_800BEAC3,&D_800E0A00};
static u8 *states[]={D_800BE93C,D_800BE940,D_800BE944,D_800BE948};
static f32 *times[]={D_800BE950,D_800BE960,D_800BE970,D_800BE980};
static const struct Row {
    u32 flags[6], ports[4][8], tick, failures, expected[4][8], count, calls[16];
} rows[] = """ + array(rows) + """;
static const struct Row *row;
static u32 step, failed;
static int action(OSPfs *p,int base) {
    for(int i=0;i<4;i++) if(p==(OSPfs *)&D_800BE760[i]){
        if(step>=row->count || row->calls[step++]!=(u32)(base+i)) failed=1;
        return (row->failures>>i)&1;
    }
    failed=1;
    return 1;
}
s32 _MakeMotorData(OSMesgQueue *q, OSPfs *p, s32 i) {
    if(q!=&D_800BE900 || (u32)i>=4 || p!=(OSPfs *)&D_800BE760[i]) failed=1;
    return action(p,0);
}
s32 osMotorStart(OSPfs *p) {return action(p,4);}
s32 osMotorStop(OSPfs *p) {return action(p,8);}
static int run(void) {
    union {u32 u; f32 f;} value;
    for(row=rows;row<rows+sizeof(rows)/sizeof(*row);row++){
        step=failed=0;
        for(int i=0;i<6;i++) *flags[i]=row->flags[i];
        value.u=row->tick; D_800BE9A4=value.f;
        for(int i=0;i<4;i++) for(int j=0;j<4;j++){
            states[j][i]=row->ports[i][j];
            value.u=row->ports[i][4+j]; times[j][i]=value.f;
        }
        func_1501C1B0();
        if(failed || step!=row->count) return 1;
        for(int i=0;i<6;i++) if(*flags[i]!=(i>0 && i<4?row->flags[i]:0)) return 2;
        for(int i=0;i<4;i++) for(int j=0;j<4;j++){
            if(states[j][i]!=row->expected[i][j]) return 3;
            value.f=times[j][i];
            if(value.u!=row->expected[i][j+4]) return 4;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src, exe = Path(tmp)/'motor.c', Path(tmp)/'motor'
            src.write_text(source + START)
            for opt in ('-O0', '-O2', '-O3'):
                subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                               cwd=ROOT, check=True)
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
