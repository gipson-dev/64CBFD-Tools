"""Replay the radial spray in retail order and retain initialized fields for native comparison."""
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, POOL, POINT = 0x1514B034, 0x800A5808, 0x23000
SAMPLE, RANDOM, OFFSET, SUBMIT = 0x150ADA68, 0x150ADA20, 0x15143874, 0x15149550

def bits(value):
    return int.from_bytes(struct.pack('>f', value), 'big')

class Spray(AreaOracle):
    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            self.hi = self.r[word >> 21 & 31] % self.r[word >> 16 & 31]
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.hi
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        i, j = self.index, len(self.records)
        a, b, c, d = self.r[4:8]
        result = sample = 0
        if target == SAMPLE:
            if len(self.calls) == 1:
                sample = (-1.5, -1.4, 0.0, 0.25, 0.5, 0.75, 0.9375, 1.0)[i % 8]
            else:
                sample = ((i * 17 + len(self.calls) * 13) % 257) / 256
        elif target == RANDOM:
            result = (i * 0x84210001 + len(self.calls) * 0x13179917) & 0xFFFFFFFF
            self.draw = result
        elif target == OFFSET:
            assert a == self.draw & 255 and d == c + 8
            assert b == bits(((i * 17 + (len(self.calls)-1) * 13) % 257) / 256 * 42)
            self.put(c, bits(j + 0.25), 4)
            self.put(d, bits(-j - 0.5), 4)
        else:
            assert target == SUBMIT
            assert tuple(self.arguments(6))[1:] == (10, 0, 0, (i * 85) & 255, 0x87654300+i)
            record = bytes(self.memory[a+k] for k in range(72))
            assert record[:12] == struct.pack('>3f', i+j+0.25, 16-i, i*2-j-0.5)
            assert record[44] == self.draw % 156 + 100
            self.records.append(record)
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xBAD00000+reg
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2], self.f[0] = result, bits(sample)

def replay(words, pool):
    seen, rows = set(), []
    for i in range(32):
        memory = dict.fromkeys(range(STACK-384, STACK+128), 0xA5)
        memory.update(enumerate(pool, POOL))
        memory.update(enumerate(struct.pack('>3f', i, 16-i, i*2), POINT))
        vm = Spray(words, memory, (POINT, (i*85)&255, 0x87654300+i, 0), entry=ENTRY, phase=i%2*8)
        vm.index, vm.records = i, []
        vm.run()
        seen.update(vm.visits)
        assert vm.calls == [SAMPLE] + [RANDOM, SAMPLE, OFFSET, SAMPLE, SAMPLE, SAMPLE, SAMPLE, RANDOM, SAMPLE, RANDOM, SUBMIT]*len(vm.records)
        rows.append(vm.records)
    return seen, rows


import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


class SprayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (ROOT/'conker/conker.us.bin').read_bytes()
        cls.pool = rom[0x24A2C8:0x24A2F4]
        cls.seen, cls.rows = replay(struct.unpack_from('>204I', rom, 0x1784E4), cls.pool)

    def test_guest(self):
        traps = {0x1514B2A8, 0x1514B2E8}
        self.assertEqual(self.seen, set(range(ENTRY, ENTRY+816, 4))-traps)
        self.assertEqual(list(map(len, self.rows)), [0, 0, 16, 18, 21, 24, 26, 27]*4)

    def test_native(self):
        src = (ROOT/'conker/include/game/radial_spray.h').read_text()
        end = src.index('} RandomEffectParams1514AD9C;') + len('} RandomEffectParams1514AD9C;')
        params = src[src.rindex('typedef struct {', 0, end):end]
        src = (ROOT/'conker/src/game/radial_spray.c').read_text()
        pos = src.index('void func_1514B034(')
        body = src[pos:src.index('\n}', pos)+2]
        header = '#include <ultra64.h>\n#include "structs.h"\n' + params + '\n'
        header += 'f32 D_800A5808 = %sf, D_800A580C = %sf;\n' % tuple(
            v.hex() for v in struct.unpack_from('>2f', self.pool))
        # Convert each initialized MIPS field to little endian, excluding padding.
        sizes = [4]*8 + [2]*3 + [1]*4 + [2] + [1]*4 + [4, 1, 3] + [4]*4
        expected = bytearray()
        for records in self.rows:
            for record in records:
                offset = 0
                for size in sizes:
                    if size != 3:
                        expected.extend(record[offset:offset+size][::-1])
                    offset += size
                self.assertEqual(offset, 72)
        header += 'static const u8 expected[] = {' + ','.join(map(str, expected)) + '};\n'
        header += 'static const int counts[] = {' + ','.join(str(len(r)) for r in self.rows) + '};\n'
        header += r"""
static int i, step, j, bad;
static u32 cursor, draw;
static const f32 initial[] = {-1.5f,-1.4f,0,0.25f,0.5f,0.75f,0.9375f,1};
static f32 func_150ADA68(void) {
    ++step;
    return step == 1 ? initial[i%8] : ((i*17 + step*13)%257)/256.0f;
}
static s32 func_150ADA20(void) {
    draw = i*0x84210001u + (++step)*0x13179917u;
    return draw;
}
static void func_15143874(s16 a, f32 radius, f32 *x, f32 *z) {
    if (a != (s16)(draw & 255) || radius != ((i*17+step*13)%257)/256.0f*42) bad=1;
    ++step;
    *x=j+0.25f;
    *z=-j-0.5f;
}
static void *func_15149550(RandomEffectParams1514AD9C *p, int a, int b, int c, int ch, u32 g) {
    const u8 *bytes=(const u8 *)p;
    int k;
    ++step;
    if (a!=10 || b || c || ch!=((i*85)&255) || g!=0x87654300u+i) bad=1;
    for (k=0;k<72;k++) {
        if (k>=53 && k<56) continue;
        if (cursor>=sizeof(expected) || expected[cursor++]!=bytes[k]) bad=1;
    }
    ++j;
    return 0;
}
"""
        harness = r"""
static int run(void) {
    for (i=0;i<32;i++) {
        struct17 point;
        point.unk0=i; point.unk4=16-i; point.unk8=2*i;
        j=step=0;
        func_1514B034(&point, i*85, 0x87654300u+i);
        if (bad || j!=counts[i] || step!=1+j*11) return 42;
    }
    return cursor==sizeof(expected) ? 0 : 42;
}
__attribute__((force_align_arg_pointer)) void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td)/'spray'
            def run(code, opt):
                subprocess.run(native_command(opt)+['-x', 'c', '-', '-o', exe],
                               input=header+code+harness, text=True, check=True, cwd=ROOT)
                return subprocess.run([exe], timeout=10).returncode
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(run(body, opt), 0)
            for old, new in [('20.0f', '18.0f'), ('42.0f', '40.0f'), ('1205.0f', '1204.0f'),
                             ('31U', '32U'), ('156U', '157U'), ('497.0f', '498.0f')]:
                self.assertIn(old, body)
                self.assertEqual(run(body.replace(old, new), '-O2'), 42)
