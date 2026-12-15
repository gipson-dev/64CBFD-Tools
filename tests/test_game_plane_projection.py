"""Validate the plane projection callback against the original instructions and ABI."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed, bits, floating
from tools.tests.test_game_channel_vertex import VertexGuest, half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN, ENTRY = 'func_1500B3B0', 0x1500B3B0
PLANE, EMIT, RNG = 0x15049350, 0x1500AF08, 0x151EF610
DISPATCH, RETURN = 0x1500C010, 0x1500C07C
POINTS, BUFFER, SCENE = 0x200000, 0x300000, 0x400000
PATTERNS, TOGGLE, SEED = 0x80082D80, 0x800BE430, 0x80091970
TABLES = [(0x8008CF00, 0x2319C0, 160), (0x8008CEE8, 0x2319A8, 4),
          (PATTERNS, 0x227840, 16), (0x80095BE0, 0x23A6A0, 132)]
TRIANGLES = [
    ((0, 0, 0), (3, 6, 0), (0, 9, 3)),
    ((3, 0, 8), (3, 5, 1), (3, 0, -8)),
    ((0, -8, 0), (0, -8, 0), (0, -8, 0)),
    ((32760, 4, -32760), (32763, 4, -32760), (32760, 4, -32757)),
    ((-71, -31, 22), (51, 20, -9), (12, -6, -48)),
]


def single(v):
    return floating(bits(v))


def project(points, dx, dz):
    a, b, c = points
    origin = [single(single(single(u/3)+single(v/3))+single(w/3)) for u, v, w in zip(a, b, c)]
    ab, ac = [[u-v for u, v in zip(a, row)] for row in (b, c)]
    normal = [single(single(ab[j]*ac[k])-single(ab[k]*ac[j])) for j, k in ((1, 2), (2, 0), (0, 1))]
    nx, ny, nz = normal
    d = single(single(single(nx*a[0])+single(ny*a[1]))+single(nz*a[2]))
    x, z = single(origin[0]+dx), single(origin[2]+dz)
    y = single(single(single(d-single(nx*x))-single(nz*z))/ny) if ny else origin[1]
    return half(int(x)), int(y), int(z)


class ProjectionGuest(VertexGuest):
    """Execute the original indirect dispatch, projection and all three callees."""

    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        rd, shift, fn = w >> 11 & 31, w >> 6 & 31, w & 63
        a, b = self.r[rs], self.r[rt]
        if op == 0 and fn == 7:
            self.r[rd] = (signed(b) >> (a & 31)) & 0xFFFFFFFF
        elif op == 0 and fn == 2:
            self.r[rd] = b >> shift
        elif op == 0 and fn == 38:
            self.r[rd] = a ^ b
        elif op == 14:
            self.r[rt] = a ^ (w & 65535)
        elif op == 17 and rs == 20 and fn == 32:
            self.f[shift] = bits(float(signed(self.f[rd])))
        elif op == 17 and rs == 16 and fn == 13:
            self.f[shift] = int(floating(self.f[rd])) & 0xFFFFFFFF
        else:
            super().execute(w)

    def prepare(self, rom, pattern, channel, points, limit, initial):
        for addr, offset, size in TABLES:
            self.memory.update(enumerate(rom[offset:offset+size], addr))
        selector = (2, 4, 6)[pattern]
        self.r[8] = (selector << 20) | 0x30020
        self.r[25], self.r[22], self.r[20], self.r[17] = 0, 0x8008CF00, 12, channel
        self.r[30], self.r[19], self.lo = 0x800DBE3C, 0x800DDD20, 0
        self.put(self.r[30], POINTS, 4)
        self.put(self.r[19], 1, 4)
        self.put(TOGGLE, initial, 2)
        self.put(SEED, 17, 4)
        self.put(0x800B0DF0, SCENE, 4)
        self.put(SCENE+24, limit, 2)
        self.put(0x800DDD18, BUFFER, 4)
        self.put(0x800DDBD0+channel, 3, 1)
        self.put(0x800DDC00, 1 << channel, 4)
        self.put(0x800DDBC0+channel, 2, 1)
        self.put(0x80095CE0+20, 4, 1)
        self.put(0x800BE438+4*channel, 617, 2)
        self.put(0x800BE43A+4*channel, -443, 2)
        self.memory.update({BUFFER+j: 165 for j in range(14*10)})
        for i, row in enumerate(points):
            address = POINTS+16*(1+i)
            self.put(POINTS+4*i, address, 4)
            for j, v in enumerate(row):
                self.put(address+2*j, v, 2)
        self.before = self.r[:]

    def run_chain(self, code):
        pc = DISPATCH
        for _ in range(5000):
            if pc == RETURN:
                break
            self.visits.add(pc)
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 20, 21) or (op, rs) == (17, 8) or (op, rt) == (1, 3):
                if op == 17:
                    take, likely = self.condition == bool(rt & 1), bool(rt & 2)
                elif op == 1:
                    take, likely = signed(self.r[rs]) >= 0, True
                else:
                    take = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                    likely = op >= 20
                if take or not likely:
                    self.visits.add(pc+4)
                    self.execute(code[pc+4])
                pc += 4+4*half(w) if take else 8
            elif op == 3 or w in (0x0320F809, 0x03E00008):
                target = 0x10000000 | ((w & 0x3FFFFFF) << 2) if op == 3 else self.r[rs]
                if w != 0x03E00008:
                    self.r[31] = pc+8
                self.visits.add(pc+4)
                self.execute(code[pc+4])
                if w != 0x03E00008:
                    size = {ENTRY: 6, PLANE: 9, EMIT: 9, RNG: 0}[target]
                    args = self.r[4:8] + [self.get(self.r[29]+4*j, 4) for j in range(4, size)]
                    self.events.append((target, tuple(map(signed, args[:size]))))
                pc = target
            else:
                self.execute(w)
                pc += 4
        else:
            raise AssertionError('callback did not return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:31] == self.before[28:31]
        assert self.r[31] == RETURN and self.f[20:] == self.saved
        return self.visits


class ProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = {}
        cls.spans = [(ENTRY, 217), (PLANE, 60), (EMIT, 187), (RNG, 12)]
        for addr, count in [*cls.spans, (DISPATCH, 27)]:
            start = addr-0x15000000+0x2D4B0
            words = struct.unpack_from(f'>{count}I', cls.rom, start)
            cls.code.update(zip(range(addr, addr+4*count, 4), words))
        src = (C/'src/game_36680.c').read_text()
        cls.fragment = src[src.index('typedef struct { f32 a[3], b[3], c[3]; } PlanePoints;'):
                           src.index('/* Emit a triangle-centroid vertex')]

    def test_linked_chain_and_tables(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        data, refs = payload(C/'build/src/game_36680.c.o', FN)
        self.assertEqual(len(refs), 16)
        self.assertEqual(bound_blob(data, refs, symbols), [self.code[ENTRY+4*j] for j in range(217)])
        for addr, off, size in TABLES + [(a, a-0x15000000+0x2D4B0, 4*n) for a, n in self.spans]:
            pos = elf_slot_offset(elf, addr, size)
            self.assertEqual(elf[pos:pos+size], self.rom[off:off+size])
        descriptors = struct.iter_unpack('>hh', self.rom[0x2319C0:0x231A60])
        self.assertEqual([(j, p) for j, (n, p) in enumerate(descriptors) if n == 4],
                         [(2, 0), (4, 1), (6, 2)])

    def test_retail_dispatch_through_rng(self):
        visited = set()
        for p, ch, rows, limit, mask in itertools.product(
                range(3), (0, 3, 15), TRIANGLES, (2, 4, 10), (0x8001, 0x7FFE)):
            vm = ProjectionGuest([0., 0., 0.])
            vm.prepare(self.rom, p, ch, rows, limit, mask)
            visited.update(vm.run_chain(self.code))
            selector = 2*p+2
            expected = [(ENTRY, (p, selector, ch, 2, 1, POINTS)),
                        (PLANE, tuple(signed(bits(v)) for row in rows for v in row))]
            ptr = vm.get(PATTERNS+4*p, 4)
            index, seed = 1, 17
            output = bytearray([165]*140)
            for j in range(3+2*p):
                dx, dz = [floating(vm.get(ptr+4+8*j+k, 4)) for k in (0, 4)]
                x, y, z = project(rows, dx, dz)
                expected.append((EMIT, (index, ch, 2, x, y, z, 128, selector, mask >> ch)))
                if index >= limit-1:
                    continue
                scales = []
                for _ in range(2):
                    expected.append((RNG, ()))
                    seed = ((4*seed+2)*(4*seed+3) & 0xFFFFFFFF) >> 2
                    scales.append(seed % 128)
                first = 256+scales[0]
                second = first+4*scales[1]
                struct.pack_into('>hhh8B', output, 14*index, x, half(y), half(z), 64+ch,
                                 4*ch+((mask >> ch) & 1), 2, 165, selector, 165,
                                 (617*first >> 10) & 255, (-443*second >> 10) & 255)
                index += 1
            self.assertEqual(vm.events, expected)
            self.assertEqual((vm.r[2], vm.get(SEED, 4), vm.get(TOGGLE, 2)),
                             (index, seed, mask ^ (1 << ch)))
            self.assertEqual(vm.writes[-1], (TOGGLE, 2))
            self.assertEqual(bytes(vm.get(BUFFER+j, 1) for j in range(140)), output)
        missing = {i for i in range(217) if ENTRY+4*i not in visited}
        self.assertEqual(missing, {185, 186, 187, 188})

    def test_fault_before_first_vertex(self):
        vm = ProjectionGuest([0., 0., 0.])
        vm.prepare(self.rom, 1, 3, TRIANGLES[0], 10, 77)
        vm.put(POINTS+4, 0, 4)
        with self.assertRaises(KeyError) as fault:
            vm.run_chain(self.code)
        self.assertEqual(fault.exception.args, (0,))
        self.assertEqual([t for t, _ in vm.events], [ENTRY])
        self.assertEqual(vm.get(TOGGLE, 2), 77)

    def test_native_projection(self):
        helper = (C/'src/game_76710.c').read_text()
        start = helper.index('void func_15049350(PlanePoints points) {')
        plane = helper[start:helper.index('\n}', start)+2]
        patterns = [(0.,), (0.5, -21., 13.)]
        for off, count in [(0x23A6A0, 3), (0x23A6BC, 5), (0x23A6E8, 7)]:
            patterns.append(struct.unpack_from(f'>{2*count+1}f', self.rom, off))
        expected = []
        for points in TRIANGLES:
            for row in patterns:
                expected.extend(project(points, x, z) for x, z in zip(row[1::2], row[2::2]))

        def array(values):
            return '{' + ','.join(array(v) if isinstance(v, (list, tuple)) else str(v)
                                  for v in values) + '}'

        source = """
typedef unsigned char u8;
typedef signed short s16;
typedef unsigned short u16;
typedef signed int s32;
typedef unsigned int u32;
typedef float f32;
f32 D_800CC210, D_800CC214, D_800CC218, D_800CC21C;
s32 func_1500AF08(s32, s32, s32, s32, s32, s32, s32, s32, s32);
""" + self.fragment + plane + """
static const s16 triangles[][3][3] = TRIANGLES;
static f32 patterns[][15] = PATTERNS;
static const s32 expected[][3] = EXPECTED;
f32 *D_80082D80[5];
u16 D_800BE430;
static int channel, cursor, count, limit, mutate, error;
static f32 replacement[] = {2, 0, 0, 21, -20};

s32 func_1500AF08(s32 index, s32 c, s32 texture, s32 x, s32 y, s32 z,
                  s32 spread, s32 flags, s32 sequence) {
    if (count >= limit) { error = 1; return index; }
    if (index != 11+3*count || c != channel || texture != -3) error = 2;
    if (spread != 128 || flags != 241 || sequence != (D_800BE430 >> c)) error = 3;
    if (mutate && count == 1) {
        if (x != 22 || y != 5 || z != -19) error = 4;
    } else {
        const s32 *v = expected[cursor+count];
        if (x != v[0] || y != v[1] || z != v[2]) error = 5;
    }
    if (mutate && !count) {
        D_80082D80[4] = replacement;
        D_800CC214 = 0.0f;
        D_800BE430 = 0x93B5;
    }
    ++count;
    return index+3;
}

int run(void) {
    const int lengths[] = {0, 1, 3, 5, 7};
    for (int t = 0; t < 5; ++t) {
        const s16 *points[3] = {triangles[t][0], triangles[t][1], triangles[t][2]};
        for (int p = 0; p < 5; ++p) {
            D_80082D80[p] = patterns[p];
            limit = lengths[p];
            for (channel = 0; channel < 16; ++channel) {
                for (int state = 0; state < 2; ++state) {
                    u16 initial = state ? 0xA581 : 0x5A7E;
                    D_800BE430 = initial;
                    count = 0;
                    int index = func_1500B3B0(p, 241, channel, -3, 11, points);
                    if (error) return error;
                    if (index != 11+3*limit || count != limit) return 6;
                    if (D_800BE430 != (initial ^ (1U << channel))) return 7;
                }
            }
            cursor += limit;
        }
    }
    const s16 *points[3] = {triangles[0][0], triangles[0][1], triangles[0][2]};
    mutate = 1;
    channel = 5;
    D_800BE430 = 0;
    cursor = 9;
    count = 0;
    limit = 2;
    int index = func_1500B3B0(4, 241, channel, -3, 11, points);
    if (error) return error;
    if (index != 17 || count != 2 || D_800BE430 != (0x93B5 ^ 32)) return 8;
    return 0;
}
"""
        src = self.path/'native.c'
        src.write_text(source.replace('TRIANGLES', array(TRIANGLES))
                       .replace('PATTERNS', array(patterns)).replace('EXPECTED', array(expected)) + START)
        binary = self.path/'native'
        proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(binary)],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=10)
        self.assertEqual(result.returncode, 0, 'native projection fixture failed')
