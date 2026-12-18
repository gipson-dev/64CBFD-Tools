"""Preset 37 texture scrolling, wrap and palette selection."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x150C4E9C
A, S, V = 0x110000, 0x120000, 0x130000
ALLOC, INDEX, LOAD, BIND = 0x10003C40, 0x1511A410, 0x1510D0EC, 0x1510D874


def fixtures():
    for n in range(128):
        mode, k = n % 4, n // 4
        speed = [100., 50., 125., 305., 0., 299.5, 99., 100.25][k % 8]
        origin = [-1050, -1024, 1023, 0, 100, -500, -1, 15][k % 8]
        first = [origin+20, -10240, -10241, 0, 45, -501, -1, 300][k % 8]
        yield (0xB4 | mode, k % 2, k % 5, int(8 <= k < 16), k // 2 % 2,
               origin, bits(speed), k % 3 + 1, [first, 10, -511, 1234])


class ScrollGuest(AreaOracle):
    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        a, b, c, d = self.r[4:8]
        result = 0
        if target == ALLOC:
            assert (a, b, c, d) == (16, 1, 0, 0)
            result = S
        elif target == INDEX:
            assert (a, b) == (A+160, S) and self.get(A+124, 4) == S
            self.put(S, self.palette, 4)
        elif target == LOAD:
            assert (c, d) == (3, 0)
            self.resource = a
            self.put(b, 0x900, 4)
            result = 0x250000
        else:
            assert target == BIND and (a, b, d) == (A, 0x250000, 4)
            assert self.get(self.r[29]+16, 4) == 5
            self.bound = c
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xABCD0000+j
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2] = result


def simulate(words, row, phase=0):
    flags, bank, count, fresh, palette, origin, speed, tick, coords = row
    memory = {}
    for base, size in ((A, 192), (S, 16), (V, 144), (STACK-96, 120),
                       (0x800BE9C0, 1), (0x800BE9E4, 4)):
        memory.update(dict.fromkeys(range(base, base+size), 0xA5))
    vm = ScrollGuest(words, memory, (A,), entry=ENTRY, phase=phase)
    vm.palette = palette
    vm.put(0x800BE9C0, bank, 1)
    vm.put(0x800BE9E4, tick, 4)
    vm.put(A+115, flags, 1)
    vm.put(A+22, count, 2)
    vm.put(A+28, A+160, 4)
    vm.put(A+124, 0 if fresh else S, 4)
    vm.put(A+40, V+128, 4)
    vm.put(V+138, origin, 2)
    vm.put(S, palette, 4)
    vm.put(S+4, origin, 2)
    vm.put(S+8, speed, 4)
    vm.put(S+12, bits(17.), 4)
    for j in range(2):
        vm.put(A+32+4*j, V+64*j, 4)
        for i, t in enumerate(coords):
            vm.put(V+64*j+16*i+10, t if j == bank else 900+i, 2)
    vm.events.clear()
    vm.run()
    assert vm.calls == ([ALLOC, INDEX] if fresh else []) + [LOAD, BIND]
    assert vm.resource == (0x1C0 if flags & 1 else 0x2C1)
    assert vm.bound == (0x250700 if palette else 0)
    assert vm.get(S+4, 2) == origin & 65535 and vm.get(A+124, 4) == S
    output = [vm.get(V+16*i+10, 2) for i in range(8)]
    return (vm.get(A+115, 1), vm.get(S+8, 4), vm.get(S+12, 4), output), vm.visits



class PresetScrollTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = ROOT / "conker"
        rom = (c / "conker.us.bin").read_bytes()
        elf = (c / "build/conker.us.elf").read_bytes()
        for address, off, size in ((ENTRY, 0xF234C, 912), (0x80088C90+37*12, 0x22D90C, 12)):
            start = elf_slot_offset(elf, address, size)
            assert elf[start:start+size] == rom[off:off+size]
        assert struct.unpack_from(">III", rom, 0x22D90C) == (ENTRY, 0, 0)
        cls.words = struct.unpack_from(">228I", rom, 0xF234C)
        src = (c / "src/game/generated_F21D0.c").read_text()
        start = src.index("extern u8 D_800BE9C0;")
        cls.fragment = src[start:src.index("\n}", src.index("void func_150C4E9C(", start))+2]

    def test_modes(self):
        seen = set()
        for n, row in enumerate(fixtures()):
            result, visits = simulate(self.words, row, 8*(n % 2))
            seen.update((pc-ENTRY)//4 for pc in visits)
            flags, bank, count, fresh, palette, origin, speed, tick, coords = row
            other = 4*(1-bank)
            self.assertEqual(result[3][other:other+4], list(range(900, 904)))
            if flags & 3 in (0, 3) and count:
                shift = 10240 if coords[0] < -10240 else 0
                self.assertEqual(result[3][4*bank], (coords[0]+shift) & 65535)
        # Two copies follow unconditional jumps. A signed remainder needs at most one correction.
        self.assertEqual(set(range(228))-seen, {50, 94, 109, 120})
        for i in (50, 94):
            self.assertEqual(self.words[i-2] >> 16, 0x1000)
        for i in (109, 120):
            self.assertEqual(self.words[i] & 65535, 1024)
            self.assertEqual(self.words[i-1] >> 26, 1)

    def test_native(self):
        rows = [(*row, *simulate(self.words, row)[0]) for row in fixtures()]
        source = '#include <ultra64.h>\nextern s32 D_800BE9E4;\n' + self.fragment + """
u8 D_800BE9C0;
s32 D_800BE9E4;
static const struct Row {
    int flags, bank, count, fresh, palette, origin;
    u32 speed;
    int tick, coords[4], outFlags;
    u32 outSpeed, outPhase, outT[8];
} rows[] = """ + array(rows) + """;
static const struct Row *row;
static ScrollRecord150C4E9C record;
static ScrollState150C4E9C state;
static Vtx verts[9];
static s8 data[4];
static int stage, failed;
s32 allocate_memory(s32 n, s32 type, s32 a, s32 b) {
    if(stage++ || n!=16 || type!=1 || a || b) failed=1;
    return (s32)&state;
}
s32 func_1511A410(s8 *p, s32 *index) {
    if(stage++!=1 || p!=data || index!=&state.palette || record.state!=&state) failed=1;
    *index=row->palette;
    return 99;
}
u32 func_1510D0EC(s32 id,s32 *extent,s32 priority,s32 retain) {
    if(stage++!=2 || id!=((row->flags&1)?0x1C0:0x2C1) || priority!=3 || retain) failed=1;
    *extent=0x900;
    return 0x250000;
}
void func_1510D874(s32 r,s32 address,s32 palette,s32 bank,s32 pbank) {
    if(stage++!=3 || r!=(s32)&record || address!=0x250000 || bank!=4 || pbank!=5 ||
       palette!=(row->palette?0x250700:0)) failed=1;
}
static int run(void) {
    union {u32 u; f32 f;} v;
    for(row=rows;row<rows+sizeof(rows)/sizeof(*row);row++){
        failed=0; stage=row->fresh?0:2;
        D_800BE9C0=row->bank; D_800BE9E4=row->tick;
        record.count=row->count; record.flags=row->flags; record.records=data;
        record.bank[0]=verts; record.bank[1]=verts+4; record.source=verts+8;
        record.state=row->fresh?NULL:&state;
        state.palette=row->palette; state.origin=row->fresh?77:row->origin;
        verts[8].v.tc[1]=row->origin;
        v.u=row->speed; state.speed=v.f; state.phase=17.0f;
        for(int j=0;j<8;j++) verts[j].v.tc[1]=j/4==row->bank?row->coords[j%4]:900+j%4;
        func_150C4E9C(&record);
        if(failed || stage!=4 || record.state!=&state || state.origin!=row->origin) return 1;
        if(record.flags!=row->outFlags) return 2;
        v.f=state.speed; if(v.u!=row->outSpeed) return 3;
        v.f=state.phase; if(v.u!=row->outPhase) return 4;
        for(int j=0;j<8;j++) if((u16)verts[j].v.tc[1]!=row->outT[j]) return 5;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src, exe = Path(tmp)/'scroll.c', Path(tmp)/'scroll'
            src.write_text(source + START)
            for opt in ('-O0', '-O2', '-O3'):
                subprocess.run([*native_command(opt), '-mstackrealign', '-Wl,--defsym,D_2C1=705',
                                '-Wl,--defsym,D_1C0=448', str(src), '-o', str(exe)], cwd=ROOT, check=True)
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
