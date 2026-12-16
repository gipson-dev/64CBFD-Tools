"""Script action 41 and its four resource submissions through the original VM."""
import csv
import math
import struct
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_event_dispatch_1509d780_callers as vm
from tools.tests import game_event_dispatch_1509d780_oracle as action
from tools.tests import test_game_random_dispatch as native
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode
from tools.tests.test_game_point_transform_match import put, read

ENTRY, FACTORY, VECTOR = 0x150EB8C4, 0x1513264C, 0x15143794
RNG, SAMPLE, ALLOC = 0x150ADA20, 0x150ADA68, 0x15167A68
ORIGIN, OFFSET, POSITIONS, IDS = 0x800A1490, 0x800A149C, 0x800A14A8, 0x800A14D8
STEP, COUNT, NODES, REFS = 0x800BE9EB, 0x800DC63C, 0x800DC460, 0x800DC468
POOL, NODE = 0x110000, 0x120000
ARGS = {RNG: 0, SAMPLE: 0, 0x15164F0C: 5, 0x150E83AC: 4, 0x151D5514: 3,
        0x151D3FF4: 3, 0x151541B8: 7, VECTOR: 4, FACTORY: 7}
HOLES = (89, 90, 91, 105, 107, 113, 118, 119)


def bits(x):
    return struct.unpack('>I', struct.pack('>f', x))[0]


def flt(x):
    return struct.unpack('>f', struct.pack('>I', x))[0]


def draw(seed, i):
    return (0, 0xffffffff, 61, 62, 0x80000000, 55, 51, 26, 25, 15, 1, 50, 0xdeadc0de)[(seed+i) % 13]


def sample(seed, i):
    return (0., 1., .5, .125, .99999, .75, .25)[(seed+3*i) % 7]


def scaled(x, factor, bias):
    return bits(flt(bits(flt(bits(x)) * flt(bits(factor)))) + flt(bits(bias)))


def vector(i):
    return (bits(-2.-i), bits(3.), bits(6.+i))


def result(seed, i):
    return 0 if (seed >> i) & 1 else POOL+0x200*i


def model(initial, seed, descriptor):
    calls, snapshots = [], []
    idx = 0

    def rng():
        nonlocal idx
        calls.append((RNG, ()))
        idx += 1
        return draw(seed, idx-1)

    def rand():
        nonlocal idx
        calls.append((SAMPLE, ()))
        idx += 1
        return sample(seed, idx-1)

    calls.append((0x15164F0C, (2, initial[STEP], 0, 255, 1)))
    calls.append((0x150E83AC, (OFFSET, rng() % 62+120, 255, 1)))
    calls.extend((addr, (ORIGIN, 255, 1)) for addr in (0x151D5514, 0x151D3FF4))
    calls.append((0x151541B8, (ORIGIN, scaled(rand(), 4, 12), 0x3fd20c49,
                               bits(rng() % 56+200), 0, 255, 1)))
    d = {i: initial[descriptor+i] for i in HOLES}
    for i, v in enumerate((bits(9.), 0x3edeb853, bits(1.), bits(1.),
                           *(read(initial, 0x800A5480+j) for j in (0, 4, 8)),
                           bits(1.), bits(1.), bits(1.))):
        put(d, i*4, v)
    put(d, 0x44, 0)
    put(d, 0x50, 0x29e9)
    d[88] = d[112] = 0
    for i in (92, 100, 108, 120):
        put(d, i, 0)
    put(d, 96, 0xff0d000c)
    d[104] = d[106] = 2
    put(d, 114, 25, 2)
    put(d, 116, 10, 2)
    for i in range(4):
        for j in (0, 4, 8):
            put(d, 40+j, read(initial, POSITIONS+12*i+j))
        calls.append((VECTOR, (rng() % 26+45, ((rng() & 15)-25) & 0xffffffff,
                               scaled(rand(), 30, 15), descriptor+52)))
        for j, v in enumerate(vector(i)):
            put(d, 52+4*j, v)
        for j in (64, 72):
            put(d, j, scaled(rand(), 15.10800076, -7.554000378))
        put(d, 76, scaled(rand(), .6170000434, -1.621000051))
        put(d, 84, rng() % 51+50, 2)
        put(d, 86, 168+i, 2)
        calls.append((FACTORY, (descriptor, 3, 255, 0, 0, 255, 1)))
        snapshots.append(bytes(d[k] for k in range(124)))
    assert idx == 31
    return calls, snapshots


class BurstGuest(vm.CallerOracle):
    def execute(self, word):
        if word >> 21 == 0x230 and word & 63 == 4:
            self.f[word >> 6 & 31] = bits(math.sqrt(flt(self.f[word >> 11 & 31])))
            return
        return super().execute(word)

    def record_call(self, t):
        if t in (vm.VM, action.ENTRY, ENTRY):
            return super().record_call(t)
        if t in ARGS:
            args = tuple(self.arguments(ARGS[t]))
            self.calls.append((t, args))
            if t == FACTORY:
                self.snapshots.append(bytes(self.memory[args[0]+j] for j in range(124)))
            return
        assert t in (ALLOC, 0x10022EC0, 0x1515D480, 0x1515D440), hex(t)

    def hook(self, t):
        seed = self.c.seed
        value = 0xdead1234
        f = 0x7fffffff
        if t in (RNG, SAMPLE):
            value = draw(seed, self.index) if t == RNG else 0xdead4321
            if t == SAMPLE:
                f = bits(sample(seed, self.index))
            self.index += 1
        elif t == VECTOR:
            for i, v in enumerate(vector(len(self.snapshots))):
                put(self.memory, self.r[7]+4*i, v)
        elif t == ALLOC:
            assert tuple(self.arguments(6)) == (25, 1, 368, 1, 255, 1)
            value = result(seed, len(self.snapshots)-1)
        elif t == 0x10022EC0:
            dst, src, size = self.arguments(3)
            assert (dst, src, size) == (result(seed, len(self.snapshots)-1)+16, self.desc, 124)
            for j in range(size):
                self.memory[dst+j] = self.memory[src+j]
            self.copies += 1
            value = dst
        elif t in (0x1515D480, 0x1515D440):
            if t == 0x1515D480:
                assert self.r[4] == 3
            value = t
        else:
            assert t in ARGS and t != FACTORY
        for i in range(4):
            self.put(self.r[29]+4*i, 0xaaaa0000+i, 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xabcd0000+i
        self.f[:20] = [0xbad00000]*20
        self.hi, self.lo = 0x11111111, 0x22222222
        self.r[2], self.f[0] = value, f


def fixture(elf, c):
    m = action.fixture(c)
    for i in range(-768, 0):
        m[action.STACK+i] = (i*17+c.seed*33+5) & 255
    put(m, action.PACKET, 0xe029)
    for addr, size in ((vm.BUILTINS, 56), (vm.CALLBACKS, 60), (action.TABLE, 160),
                       (ORIGIN, 108), (0x800A5480, 12), (0x800A3868, 4)):
        vm.memory_data(m, elf, addr, size)
    for addr in (vm.COUNTER, vm.RESULT, vm.RESULTPTR):
        put(m, addr, 0x11223344)
    put(m, STEP, (c.seed*17) & 255, 1)
    put(m, COUNT, 1)
    put(m, 0x80082FA0, 0)
    put(m, NODES, NODE)
    for i in range(4):
        put(m, REFS+2*(168+i), 1, 2)
        put(m, NODE+16*i+12, 168+i, 2)
        put(m, NODE+16*i+4, NODE+16*(i+1))
        m.update({POOL+512*i+j: 0xcc for j in range(368)})
    return m


class BurstTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.rom = (cls.conker/'conker.us.bin').read_bytes()
        cls.elf = (cls.conker/'build/conker.us.elf').read_bytes()
        cls.code = list(vm.original(cls.rom, ENTRY, 956))

    def test_vm(self):
        code = {vm.LOOP: 0}
        for addr, count in ((vm.VM, 35), (action.ENTRY, 95), (FACTORY, 256)):
            code.update({addr+4*i: w for i, w in enumerate(vm.original(self.rom, addr, 4*count))})
        code.update({ENTRY+4*i: w for i, w in enumerate(self.code)})
        visited = set()
        for seed in range(16):
            for phase in (0, 8):
                c = action.Case(command=41, seed=seed, phase=phase)
                m = fixture(self.elf, c)
                machine = BurstGuest(vm.original(self.rom, vm.OUTER, vm.OUTER_END-vm.OUTER),
                                     m, c, entry=vm.OUTER, connected=code)
                machine.r[21], machine.r[10] = action.PACKET, 4
                machine.snapshots, machine.index, machine.copies = [], 0, 0
                machine.code = WindowCode(machine.code, machine)
                machine.code.ends = (vm.LOOP,)
                before, fp = machine.r[:], machine.f[:]
                machine.desc = action.STACK+phase-8-16-24-272+148
                calls, snapshots = model(m, seed, machine.desc)
                with self.assertRaises(WindowBoundary):
                    machine.run()
                visited.update(machine.visits)
                self.assertEqual(machine.calls, [(vm.VM, (action.PACKET,)),
                                 (action.ENTRY, (41, action.PACKET)), (ENTRY, ())]+calls)
                self.assertEqual([(i, j, a, b) for i, (got, want) in enumerate(zip(machine.snapshots, snapshots))
                                  for j, (a, b) in enumerate(zip(got, want)) if a != b], [])
                self.assertEqual(machine.r[16:23]+machine.r[28:31], before[16:23]+before[28:31])
                self.assertEqual(machine.f[20:], fp[20:])
                self.assertEqual(machine.r[23], 0x150ae004)
                self.assertEqual(machine.r[31], 0x150ae004)
                self.assertEqual(machine.r[2], result(seed, 3))
                self.assertEqual(read(machine.memory, vm.RESULT), result(seed, 3))
                self.assertEqual(read(machine.memory, vm.RESULTPTR), vm.RESULT)
                self.assertEqual(read(machine.memory, vm.COUNTER), 0)
                self.assertEqual(machine.index, 31)
                self.assertEqual(machine.copies, 4-seed.bit_count())
                self.assertEqual(read(machine.memory, COUNT), 1+machine.copies)
                for i, data in enumerate(snapshots):
                    dst = result(seed, i)
                    self.assertEqual(read(machine.memory, REFS+2*(168+i), 2), 1+int(bool(dst)))
                    if dst:
                        self.assertEqual(bytes(machine.memory[dst+16+j] for j in range(124)), data)
                want = dict(m)
                put(want, vm.COUNTER, 0)
                put(want, vm.RESULT, result(seed, 3))
                put(want, vm.RESULTPTR, vm.RESULT)
                put(want, COUNT, 1+machine.copies)
                for i, data in enumerate(snapshots):
                    dst = result(seed, i)
                    if not dst:
                        continue
                    put(want, REFS+2*(168+i), 2, 2)
                    want.update({dst+16+j: v for j, v in enumerate(data)})
                    for off in (0x12c, 0x12d, 0x148, 0x149, 0x150):
                        want[dst+off] = 0
                    for off in (0x128, 0x130, 0x134, 0x138, 0x13c, 0x158, 0x15c, 0x160):
                        put(want, dst+off, 0)
                    length = math.sqrt(sum(flt(v)**2 for v in vector(i)))
                    for off, v in [(0x8c, NODE+16*i), (0x110, bits(-10000)), (0x140, bits(length)),
                                   (0x144, bits(1)), (0x14c, 3), (0x154, 0x1515d480),
                                   (0x164, 0x1515d440), (0x168, 255)]:
                        put(want, dst+off, v)
                for mem in (machine.memory, want):
                    for address in range(action.STACK+phase-392, action.STACK+phase):
                        mem.pop(address, None)
                self.assertEqual(machine.memory, want)
        # The unsigned conversion cannot be negative after % 56 + 200.
        # The remaining two words trap on zero divisors, fixed at 26 and 51.
        self.assertEqual([i for i in range(239) if ENTRY+4*i not in visited],
                         [70, 71, 72, 73, 175, 203])

    def test_owner_and_literals(self):
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        for start, size in [(ENTRY, 956), (action.ENTRY, 380), (0x150EB430, 2704)]:
            off = elf_slot_offset(self.elf, start, size)
            pos = start-0x15000000+0x2d4b0
            self.assertEqual(self.elf[off:off+size], self.rom[pos:pos+size])
        off = elf_slot_offset(self.elf, ORIGIN, 108)
        self.assertEqual(self.elf[off:off+108], self.rom[0x245f50:0x245fbc])
        blob, refs = payload(self.conker/'build/src/game/generated_1188E0.c.o', 'func_150EB8C4')
        self.assertEqual((len(blob), len(refs)), (956, 39))
        self.assertEqual(bound_blob(blob, refs, symbols), self.code)
        self.assertEqual(sorted(struct.unpack_from('>H', blob, i+2)[0]
                                for i, rr in refs.items() if rr[0] == ('R_MIPS_LO16', 'D_800A14EC')),
                         [0, 4, 8, 12])
        with (self.conker/'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_150EB8C4' for r in csv.DictReader(f)))

    def test_native_draw_order(self):
        source = (self.conker/'src/game/generated_1188E0.c').read_text()
        source = source[:source.index('/* Recovered record')] + source[
            source.index('s32 func_150ADA20(void);'):source.index('/* Snapshot the resource')]
        stream = []
        for seed in range(16):
            m = fixture(self.elf, action.Case(command=41, seed=seed))
            desc = action.STACK-172
            calls, snapshots = model(m, seed, desc)
            index = iteration = 0
            for addr, args in calls:
                stream.append(addr)
                if addr == RNG:
                    stream.append(draw(seed, index))
                    index += 1
                elif addr == SAMPLE:
                    stream.append(bits(sample(seed, index)))
                    index += 1
                elif addr == VECTOR:
                    stream.extend(args[:3])
                    stream.extend(vector(iteration))
                elif addr == FACTORY:
                    stream.extend(args[1:])
                    stream.extend(x for j, x in enumerate(snapshots[iteration]) if j not in HOLES)
                    stream.append(result(seed, iteration))
                    iteration += 1
                else:
                    stream.extend(args)
        stream.extend([0]*32)
        def values(items):
            return ','.join(hex(v)+'U' for v in items)
        self.fixture = source + '\nstatic const u32 trace[] = {\n' + '\n'.join(
            values(stream[i:i+12])+',' for i in range(0, len(stream), 12)) + '\n};\n'
        self.fixture += 'static const u32 vectors[] = {' + values(
            [read(m, POSITIONS+i*4) for i in range(12)] +
            [read(m, 0x800A5480+i*4) for i in range(3)]) + '};\n'
        self.fixture += r'''
static u32 cursor, error;
static u32 raw(f32 f) { union { f32 f; u32 u; } x = {f}; return x.u; }
static f32 value(u32 u) { union { u32 u; f32 f; } x = {u}; return x.f; }
static u32 take(void) {
    if (cursor >= sizeof(trace)/sizeof(*trace)) { error = 1; return 0; }
    return trace[cursor++];
}
static void check(u32 x) { if (take() != x) error = 1; }
u8 D_800BE9EB, D_800A14D8[4] = {168,169,170,171};
struct17 D_800A1490, D_800A149C;
vertex D_800A14A8[4], D_800A5480;
f32 D_800A14E8 = .4350000322f;
s32 func_150ADA20(void) { check(0x150ada20); return (s32)take(); }
f32 func_150ADA68(void) { check(0x150ada68); return value(take()); }
void func_15164F0C(u8 a, u8 b, s32 c, u8 d, s32 e) {
    check(0x15164f0c); check(a); check(b); check(c); check(d); check(e);
}
void func_150E83AC(struct17 *p, s16 a, u8 b, s32 c) {
    check(0x150e83ac); check(p == &D_800A149C ? 0x800a149c : 0); check(a); check(b); check(c);
}
void func_151D5514(struct17 *p, u8 a, s32 b) {
    check(0x151d5514); check(p == &D_800A1490 ? 0x800a1490 : 0); check(a); check(b);
}
void func_151D3FF4(struct17 *p, u8 a, s32 b) {
    check(0x151d3ff4); check(p == &D_800A1490 ? 0x800a1490 : 0); check(a); check(b);
}
u8 *func_151541B8(struct17 *p, f32 a, f32 b, f32 c, f32 d, u8 e, s32 f) {
    check(0x151541b8); check(p == &D_800A1490 ? 0x800a1490 : 0);
    check(raw(a)); check(raw(b)); check(raw(c)); check(raw(d)); check(e); check(f);
    return 0;
}
void func_15143794(s16 a, s16 b, f32 c, vertex *v) {
    check(0x15143794); check(a); check(b); check(raw(c));
    v->x = value(take()); v->y = value(take()); v->z = value(take());
}
void *func_1513264C(u8 *p, s32 a, s32 b, struct ExtendedState15F680 *c, s32 d, u8 e, s32 f) {
    u32 i, swap;
    check(0x1513264c); check(a); check(b); check((u32)c); check(d); check(e); check(f);
    for (i = 0; i < 124; ++i) {
        if ((i >= 89 && i <= 91) || i == 105 || i == 107 || i == 113 ||
            i == 118 || i == 119) continue;
        swap = (i < 84 || (i >= 92 && i < 96) || (i >= 108 && i < 112) || i >= 120) ? 3 :
               ((i >= 84 && i < 88) || (i >= 114 && i < 118)) ? 1 : 0;
        check(p[i ^ swap]);
    }
    return (void *)take();
}
'''
        self.run_host(r'''
u32 i;
for (i = 0; i < 5; i++) {
    vertex *p = i == 4 ? &D_800A5480 : &D_800A14A8[i];
    p->x = value(vectors[3*i]);
    p->y = value(vectors[3*i+1]);
    p->z = value(vectors[3*i+2]);
}
for (i = 0; i < 16; i++) {
    D_800BE9EB = (u8)(i*17);
    if ((u32)func_150EB8C4() != ((i & 8) ? 0U : 0x110600U)) return 2;
    if (error) return 3;
}
if (cursor+32 != sizeof(trace)/sizeof(*trace)) return 4;
''')


if __name__ == '__main__':
    unittest.main()
