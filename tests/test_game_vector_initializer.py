"""Check the forty-vector initializer at its four US call sites and in native C."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_plane_projection import ProjectionGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY = 'func_15008E10', 0x15008E10
COUNT, IDS, BUFFERS, SOURCES = 0x800DDE50, 0x800DDE54, 0x800DDE60, 0x8008D050
ALLOC, OUT = 0x10003C40, 0x200000
SEEDS = (-32768, -1, 0, 1, 32767)


class SampleGuest(ProjectionGuest):
    def simulate(self, words, source, slot, seed, redirect):
        record = SOURCES+24*source
        index = slot+int(redirect)
        for ptr, size in ((self.STACK-24, 40), (COUNT, 32), (record, 24), (OUT-4, 488)):
            self.memory.update(enumerate(bytes([165])*size, ptr))
        self.put(COUNT, slot, 1)
        self.put(record+20, seed & 65535, 2)
        self.r[4] = source
        self.writes.clear()
        pc = calls = 0
        for _ in range(1400):
            assert 0 <= pc < len(words)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5):
                take = (self.r[rs] == self.r[rt]) == (op == 4)
                self.execute(words[pc+1])
                pc += 1+half(w) if take else 2
            elif w == 0x03E00008:
                self.execute(words[pc+1])
                break
            elif op == 3:
                assert 0x10000000 | (w & 0x3FFFFFF)*4 == ALLOC
                self.r[31] = ENTRY+4*pc+8
                self.execute(words[pc+1])
                assert self.r[29] == self.STACK-24 and self.r[4:8] == [480, 1, 0, 0]
                assert self.get(IDS+slot, 1) == source and self.get(COUNT, 1) == slot
                assert self.get(BUFFERS+4*index, 4) == 0xA5A5A5A5
                if redirect:
                    self.put(COUNT, index, 1)
                for i in (*range(1, 16), 24, 25):
                    self.r[i] = 0xBAD00000+i
                self.r[2] = OUT
                calls += 1
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('initializer did not return')
        assert calls == 1 and self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert self.get(BUFFERS+4*index, 4) == OUT and self.get(COUNT, 1) == index+1
        assert self.get(record+23, 1) == 0 and self.get(IDS+slot, 1) == source
        stores = [(a, n) for a, n in self.writes if not self.STACK-24 <= a <= self.STACK+4-n]
        expected = [(IDS+slot, 1)] + [(BUFFERS+4*index, 4)]
        expected += [(OUT+i, 4) for i in range(0, 480, 4)]
        assert stores == expected+[(OUT+476, 4), (record+23, 1), (COUNT, 1)]
        return [self.get(OUT+i, 4) for i in range(0, 480, 4)]


class VectorInitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = struct.unpack_from('>206I', cls.rom, 0x362C0)
        src = (C/'src/game_362B0.c').read_text()
        cls.fragment = src[src.index('void func_15008E00(void)'):]

    def test_linked_initializer(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game_362B0.c.o', FN)
        self.assertEqual((len(raw), len(refs)), (824, 11))
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), self.words)
        for addr, n in ((ENTRY-16, 848), (0x1500E890, 48), (0x15011360, 128), (ALLOC, 44)):
            pos = addr-0x15000000+0x2D4B0 if addr != ALLOC else 0x3C40
            off = elf_slot_offset(elf, addr, n)
            self.assertEqual(elf[off:off+n], self.rom[pos:pos+n])
        for site in (0x1500E8A0, 0x1500E8A8, 0x15011370, 0x15011378):
            self.assertEqual(struct.unpack_from('>I', elf, elf_slot_offset(elf, site, 4))[0],
                             0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))

    def test_guest(self):
        for src in range(4):
            for seed in SEEDS:
                for redirect in (False, True):
                    result = SampleGuest([0., 0., 0.]).simulate(self.words, src, src % 2, seed, redirect)
                    self.assertEqual(result, [0]*119+[bits(float(seed))])

    def test_native(self):
        source = """
#include <ultra64.h>
u8 D_800DDE50;
""" + self.fragment + """
u8 D_800DDE54[4];
SampleVector *D_800DDE60[4];
SampleSource D_8008D050[4];
static SampleVector buffer[42];
static int calls, bad, slot, id, redirect;
s32 allocate_memory(s32 bytes, s32 color, s32 side, s32 flags) {
    if (bytes!=480 || color!=1 || side!=0 || flags!=0 || D_800DDE50!=slot ||
        D_800DDE54[slot]!=id || D_800DDE60[slot+redirect]) bad=1;
    calls++;
    D_800DDE50+=redirect;
    return (s32)(buffer+1);
}
static u32 raw(f32 f) { union { f32 f; u32 u; } v={f}; return v.u; }
int run(void) {
    static const s16 values[]={-32768,-1,0,1,32767};
    if(sizeof(SampleSource)!=24 || sizeof(SampleVector)!=12) return 1;
    for(id=0;id<4;id++) for(int k=0;k<5;k++) for(redirect=0;redirect<2;redirect++) {
        calls=bad=0;
        D_800DDE50=99;
        func_15008E00();
        if(D_800DDE50) return 2;
        slot=id%2;
        D_800DDE50=slot;
        for(int j=0;j<4;j++) {
            D_800DDE54[j]=165;
            D_800DDE60[j]=0;
            D_8008D050[j].initialValue=j==id ? values[k] : 31;
            D_8008D050[j].state=165;
        }
        for(int j=0;j<42;j++) buffer[j]=(SampleVector){7,8,9};
        func_15008E10(id);
        if(calls!=1 || bad || D_800DDE50!=slot+redirect+1) return 3;
        for(int j=0;j<4;j++) {
            if(D_800DDE54[j]!=(j==slot ? id : 165)) return 4;
            if(D_800DDE60[j]!=(j==slot+redirect ? buffer+1 : 0)) return 5;
            if(D_8008D050[j].state!=(j==id ? 0 : 165)) return 6;
        }
        for(int j=0;j<42;j++) {
            int guard=j==0 || j==41;
            if(raw(buffer[j].x)!=raw(guard ? 7 : 0) || raw(buffer[j].y)!=raw(guard ? 8 : 0) ||
               raw(buffer[j].z)!=raw(guard ? 9 : j==40 ? values[k] : 0)) return 7;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'vectors.c', Path(temp)/'vectors'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native initializer failed')
