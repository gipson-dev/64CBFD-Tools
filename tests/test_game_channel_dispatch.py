"""Compare channel startup, descriptor dispatch and timer writes with the US image."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_channel_vertex import CALLERS, half
from tools.tests.test_game_plane_projection import ProjectionGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, SCENE, POINTS, BUFFER = 0x1500BEC0, 0x200000, 0x300000, 0x400000
HANDLERS = (0x1500B1F4, 0x1500B714, 0x1500B8F4, 0x1500BAB8, 0x1500B3B0, 0x1500BC7C)
COUNT, TABLE, RULES = 0x800DDD20, 0x8008CEB8, 0x8008CF00
RESET, PRESET, ALLOC, SETUP, RANGE, RNG = (
    0x1500BE68, 0x1500AD84, 0x10003C40, 0x1510F800, 0x1517B89C, 0x151EF610)
CASES = [(0, 0, 1, 41), (43, 6, 0, 41), (43, 29, 1, 41),
         (43, 6, 1, 41), (43, 0, 0, -1), (43, 0, 0, 0), (43, 0, 0, None)]
DESCRIPTORS = [0xFFF00000] + [
    0xFF80001F | (i % 8 << 20) | (([1, 7, 8, 9, 15][i // 8]) << 16) | (i % 4 << 5)
    for i in range(40)]


class DispatchGuest(ProjectionGuest):
    """Intercept external calls, including all six function pointers."""

    def execute(self, w):
        if w >> 26 == 0 and w & 63 == 42:
            a, b = self.r[w >> 21 & 31], self.r[w >> 16 & 31]
            self.r[w >> 11 & 31] = int(signed(a) < signed(b))
        else:
            super().execute(w)

    def intercept(self, target):
        assert self.r[29] == self.STACK-72
        args = self.r[4:8]
        if target in HANDLERS:
            args += [self.get(self.r[29]+k, 4) for k in (16, 20)]
        result = 0
        if target == RESET:
            self.put(COUNT, 0, 4)
        elif target == PRESET:
            assert args[:3] == [self.presets, 65535-self.presets, 32768+self.presets]
            self.presets += 1
            self.put(SCENE+24, 44, 2)
        elif target == ALLOC:
            assert args == [616, 1, 2, 0] and self.presets == 15
            result = BUFFER
        elif target == SETUP:
            assert args[0] == 0 and self.get(0x800DDD18, 4) == BUFFER
        elif target in HANDLERS:
            i = len(self.calls)
            assert self.r[31] == 0x1500C07C
            assert args[4:] == [i, POINTS+12*(i+1)]
            self.calls.append([HANDLERS.index(target), signed(args[0]), *args[1:4]])
            result = i+1
        elif target == RANGE:
            n = len(self.calls)
            assert args[:2] == [0, (n-1) & 0xFFFFFFFF] and not self.get(0x8008CEB4, 4)
            assert self.get(COUNT, 4) == n
            assert all(self.get(BUFFER+j, 1) == (0 if j % 14 == 11 and j < n*14 else 165)
                       for j in range(14*44))
        else:
            assert target == RNG
            self.rolls += 1
            result = self.rolls*317-20001
        self.events.append(target)
        for j in (*range(1, 16), 24, 25):
            self.r[j] = 0xBAAD0000+j
        self.r[2] = result & 0xFFFFFFFF

    def simulate(self, rom, code, limit, mode, enabled, count):
        self.memory.update(enumerate(rom[0x231978:0x231A60], TABLE))
        self.memory.update({BUFFER+j: 165 for j in range(14*44)})
        self.calls, self.presets, self.rolls = [], 0, 0
        self.put(0x800B0DF0, SCENE, 4)
        self.put(SCENE+24, limit, 2)
        self.put(0x800BE9F0, mode, 4)
        self.put(0x80038080, enabled, 1)
        self.put(0x800DBE3C, POINTS, 4)
        self.put(0x800DBE5C, 0 if count is None else 0x500000, 4)
        self.put(0x800DBE4C, 41 if count is None else count, 4)
        self.put(0x8008CEB4, 123, 4)
        for i, d in enumerate(DESCRIPTORS):
            self.put(0x500000+4*i, d, 4)
        for i in range(15):
            self.put(0x800BE4A0+4*i, 65535-i, 2)
            self.put(0x800BE4A2+4*i, 32768+i, 2)
            self.put(0x800BE478+2*i, 65535, 2)
            self.put(0x800DDC80+i, i % 5, 1)
            self.put(0x800DDBD0+i, i*17, 1)
        pc = 0
        for _ in range(10000):
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 6, 20, 21):
                take = signed(self.r[rs]) <= 0 if op == 6 else self.r[rs] == self.r[rt]
                if op in (5, 21):
                    take = not take
                if take or op < 20:
                    self.execute(code[pc+1])
                pc += 1+half(w) if take else 2
            elif op == 3 or w in (0x0320F809, 0x03E00008):
                if w == 0x03E00008:
                    self.execute(code[pc+1])
                    break
                dest = self.r[rs] if not op else 0x10000000 | (w & 0x3FFFFFF) << 2
                self.r[31] = ENTRY+4*(pc+2)
                self.execute(code[pc+1])
                self.intercept(dest)
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('dispatcher did not return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        return self


def array(rows):
    return '{' + ','.join(array(r) if isinstance(r, (tuple, list)) else str(r) for r in rows) + '}'


class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.path = Path(temp.name)
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = struct.unpack_from('>198I', cls.rom, 0x39370)
        cls.source = (C/'src/game_36680.c').read_text()
        cls.fragment = cls.source[cls.source.index('typedef struct { s16 callback, parameter; } ChannelRule36680;'):
                                  cls.source.index('\n}', cls.source.index('void func_1500BEC0(void) {'))+2]
        cls.runs = [DispatchGuest([0., 0., 0.]).simulate(cls.rom, cls.code, *case) for case in CASES]

    def test_linked_dispatch(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game_36680.c.o', 'func_1500BEC0')
        self.assertEqual(len(refs), 49)
        self.assertEqual(bound_blob(raw, refs, symbols), list(self.code))
        for a, n, _ in [*CALLERS, (ENTRY, 200, 0), (0x1500E56C, 2, 0)]:
            pos = elf_slot_offset(elf, a, n*4)
            off = a-0x15000000+0x2D4B0
            self.assertEqual(elf[pos:pos+4*n], self.rom[off:off+4*n])
        pos = elf_slot_offset(elf, TABLE, 232)
        self.assertEqual(elf[pos:pos+232], self.rom[0x231978:0x231A60])
        self.assertEqual(struct.unpack_from('>18I', elf, pos)[::3], HANDLERS)

    def test_guest_call_order(self):
        for i, vm in enumerate(self.runs):
            events = [RESET]
            if i >= 3:
                events += [PRESET]*15 + [ALLOC, SETUP]
                events += [HANDLERS[x[0]] for x in vm.calls] + [RANGE] + [RNG]*116
            self.assertEqual(vm.events, events)
            self.assertEqual(len(vm.calls), 40 if i == 3 else 0)
        self.assertEqual({c[0] for c in self.runs[3].calls}, set(range(6)))

    def test_native_dispatch(self):
        # Compile the six real signatures against the shared table type.
        vm = self.runs[3]
        rows = list(struct.iter_unpack('>hh', self.rom[0x2319C0:0x231A60]))
        vertex = self.source.index('} ChannelVertex36680;')
        start = self.source.rindex('typedef struct {', 0, vertex)
        source = """
typedef unsigned char u8;
typedef signed short s16;
typedef unsigned short u16;
typedef unsigned int u32;
typedef int s32;
typedef const s16 *InterpolationPoints36680[3];
struct Scene { u8 pad[24]; u16 pad18[1]; } scene, *D_800B0DF0 = &scene;
struct Preset { u16 id, retained; } D_800BE4A0[15];
s32 D_800BE9F0, D_800DDD20, D_800DBE3C, D_800DBE4C, D_800DBE5C;
u8 D_80038080, D_800DDC80[15], D_800DDBD0[15];
u16 D_800BE478[15];
void func_1500BE68(void);
void func_1500AD84(s32, u32, u32);
s32 func_151EF610(void);
""" + self.source[start:vertex+len('} ChannelVertex36680;')] + """
ChannelVertex36680 *D_800DDD18, buffer[44];
""" + self.fragment + """
s32 D_8008CEB4;
u16 D_800DDC90[60];
u8 D_800DDC10[15];
ChannelRule36680 D_8008CF00[5][8] = RULES;
static const int expected[40][5] = CALLS;
static u32 data[41] = DATA;
static const u16 phases[60] = PHASES;
static const u8 bytes[15] = BYTES;
static int step, calls, rolls, error;
void func_1500BE68(void) {
    if (step++) error = 1;
    D_800DDD20 = 0;
}
void func_1500AD84(s32 i, u32 id, u32 retained) {
    if (step++ != i+1 || id != 65535u-i || retained != 32768u+i) error = 2;
    scene.pad18[0] = 44;
}
s32 allocate_memory(s32 size, s32 color, s32 side, s32 flags) {
    if (step++ != 16 || size != 616 || color != 1 || side != 2 || flags) error = 3;
    return (s32)buffer;
}
void func_1510F800(s32 context) {
    if (step++ != 17 || context || D_800DDD18 != buffer) error = 4;
}
static s32 emit(int type, int p, int f, int c, int t, int v, const s16 *const *points) {
    if (step != 18 || calls >= 40 || v != calls || (s32)points != 0x300000+12*(1+calls)) {
        error = 5;
        return 0;
    }
    const int *e = expected[calls];
    if (e[0]!=type || e[1]!=p || e[2]!=f || e[3]!=c || e[4]!=t) error = 6;
    return ++calls;
}
s32 func_1517B89C(s32 first, s32 last) {
    if (step++ != 18 || first || last != calls-1 || D_8008CEB4 || D_800DDD20 != calls) error = 7;
    for (int i=0; i<616; i++)
        if (((u8 *)buffer)[i] != ((i%14 == 11 && i < calls*14) ? 0 : 165)) error = 8;
    return 0;
}
s32 func_151EF610(void) {
    if (step != 19) error = 9;
    return ++rolls * 317 - 20001;
}
int run(void) {
    int modes[][4] = CASES;
    for (int k=0; k<7; k++) {
        step = calls = rolls = 0;
        scene.pad18[0] = modes[k][0];
        D_800BE9F0 = modes[k][1];
        D_80038080 = modes[k][2];
        D_800DBE4C = modes[k][3];
        D_800DBE3C = 0x300000;
        D_800DBE5C = k == 6 ? 0 : (s32)data;
        D_8008CEB4 = 123;
        for (int i=0; i<15; i++) {
            D_800BE4A0[i].id = 65535-i;
            D_800BE4A0[i].retained = 32768+i;
            D_800BE478[i] = 65535;
            D_800DDC80[i] = i%5;
            D_800DDBD0[i] = i*17;
        }
        for (int i=0; i<616; i++) ((u8 *)buffer)[i] = 165;
        for (int i=0; i<60; i++) D_800DDC90[i] = 123;
        func_1500BEC0();
        if (error) return error;
        if (step != (k<3 ? 1 : 19) || rolls != (k<3 ? 0 : 116)) return 10;
        if (calls != (k==3 ? 40 : 0)) return 11;
        for (int i=0; i<15; i++) {
            if (D_800BE478[i] != ((k==3 && (i==0 || (i>=6 && i<=8) || i==14)) ? 7 : 65535)) return 12;
            if (k>=3 && D_800DDC10[i] != bytes[i]) return 13;
        }
        for (int i=0; i<60; i++)
            if (D_800DDC90[i] != (k<3 ? 123 : phases[i])) return 14;
    }
    return 0;
}
"""
        for index, addr in enumerate(HANDLERS):
            start = self.source.index(f's32 func_{addr:X}(')
            signature = self.source[start:self.source.index('{', start)]
            param = ('count', 'amount', 'count', 'count', 'pattern', 'count')[index]
            source += signature + '{ return emit(' + str(index) + ', ' + param + (
                ', flags, channel, texture, vertexIndex, points); }\n')
        source += 'ChannelHandler36680 D_8008CEB8[] = {' + ','.join(
            f'{{func_{addr:X},0,0}}' for addr in HANDLERS) + '};\n'
        for name, values in {
            'RULES': [rows[j:j+8] for j in range(0, 40, 8)], 'CALLS': vm.calls,
            'DATA': DESCRIPTORS, 'PHASES': [vm.get(0x800DDC90+2*j, 2) for j in range(60)],
            'BYTES': [vm.get(0x800DDC10+j, 1) for j in range(15)],
            'CASES': [(*row[:3], 41 if row[3] is None else row[3]) for row in CASES],
        }.items():
            source = source.replace(name, array(values))
        src, binary = self.path/'native.c', self.path/'native'
        src.write_text(source + START)
        proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(binary)],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=10)
        self.assertEqual(result.returncode, 0, 'native dispatch fixture failed')
