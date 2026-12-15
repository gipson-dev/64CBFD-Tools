"""Compare the US text resource cache with independent packed-string fixtures."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_decimal_display import DecimalGuest
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY = 'func_151E6964', 0x151E6964
FREE, LOAD, ALLOC = 0x10004074, 0x1502B5C8, 0x10003C40
GROUP, LAST, SELECTION = 0x800E0BEA, 0x800BEAAB, 0x800E0BD3
GLOBALS = (0x800E0BD4, 0x8008FDD8, 0x800E0BD8, 0x800E0B88)
PRIMARY, SECONDARY, INDEX, EXTRA = (0x200000, 0x210000, 0x220000, 0x230000)
CASES = list(itertools.product((0, 1, 2, 4, -1, 256, 257), (0, 1, -1),
                               ((2, 2), (3, 2), (-1, 255)), range(4), range(2)))


def pack(parts):
    offsets, data = [], bytearray()
    for i, part in enumerate(parts):
        offsets.append(len(data))
        data.extend(part + bytes(1 + i % 3))
    return data + b'!', offsets


BLOCKS = [pack([b'x']), pack([b'', b'abc', b'\x80', b'last'])]
AUX = pack([bytes([i+1]) * (1+i % 5) for i in range(80)])


def initial(mask):
    return [11 if mask & 1 else 0, 12 if mask & 2 else 0, 13, 14]


def expected(selection, previous, groups, mask, block):
    group, last = groups
    primary, secondary, index, extra = initial(mask)
    events, first, second = [], [], []
    if group != last:
        previous = 0
    if previous != selection:
        if primary:
            events.append((FREE, primary, 0))
            primary = 0
            if secondary:
                events.extend((FREE, p, 0) for p in (secondary, extra, index))
                secondary = 0
        previous = selection
        if selection & 255:
            first = [PRIMARY+i for i in BLOCKS[block][1]]
            primary, index = PRIMARY, INDEX
            events.extend([(LOAD, group & 255, selection-1), (ALLOC, 4*(len(first)+1), 0)])
            if selection == 1:
                second = [SECONDARY+i for i in AUX[1]]
                secondary, extra = SECONDARY, EXTRA
                events.extend([(LOAD, group & 255, 2), (ALLOC, 320, 0)])
    state = [group & 255, previous & 255, primary, secondary, index, extra]
    return events, state, first, second


class TextGuest(DecimalGuest):
    def execute(self, w):
        if w >> 26 == 32:  # lb
            addr = (self.r[w >> 21 & 31] + half(w)) & 0xFFFFFFFF
            value = self.get(addr, 1)
            self.r[w >> 16 & 31] = ((value ^ 128)-128) & 0xFFFFFFFF
        else:
            super().execute(w)

    def dispatch(self, target):
        assert self.r[29] == self.STACK-64
        a, b, c, d = self.r[4:8]
        if target == FREE:
            self.events.append((FREE, a, 0))
            result = 0
        elif target == LOAD:
            assert (a, b, c) == (self.STACK-16, 3, 28)
            self.events.append((LOAD, d, signed(self.get(self.STACK-48, 4))))
            result = (PRIMARY, SECONDARY)[self.loads]
            self.put(a, len(self.blocks[self.loads])-1, 4)
            self.loads += 1
        else:
            assert target == ALLOC and (b, c, d) == (1, 0, 0)
            self.events.append((ALLOC, a, 0))
            result = (INDEX, EXTRA)[self.allocations]
            self.allocations += 1
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xCAFE0000+i
        self.r[2] = result

    def simulate(self, words, selection, previous, groups, mask, block, truncate=None):
        self.blocks = BLOCKS[block][0], AUX[0]
        for base, data in zip((PRIMARY, SECONDARY), self.blocks):
            self.memory.update(enumerate(data[:-1] if truncate == base else data, base))
        for addr, value in zip((GROUP, LAST, SELECTION), (*groups, previous)):
            self.put(addr, value & 255, 1)
        for addr, value in zip(GLOBALS, initial(mask)):
            self.put(addr, value, 4)
        self.writes.clear()
        self.r[4] = selection & 0xFFFFFFFF
        pc = self.loads = self.allocations = 0
        for _ in range(12000):
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 20, 21):
                take = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                if take or op < 20:
                    self.execute(words[pc+1])
                pc += 1+half(w) if take else 2
            elif op == 3 or w == 0x03E00008:
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(words[pc+1])
                if op != 3:
                    break
                self.dispatch(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('text indexer did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        tables = ([], [])
        for addr, size in self.writes:
            if self.STACK-64 <= addr <= self.STACK+4-size:
                continue
            if (addr in GLOBALS and size == 4) or (addr in (LAST, SELECTION) and size == 1):
                continue
            table = int(addr >= EXTRA)
            assert size == 4 and addr == (INDEX, EXTRA)[table]+4*len(tables[table])
            tables[table].append(self.get(addr, 4))
        state = [self.get(LAST, 1), self.get(SELECTION, 1)] + [self.get(p, 4) for p in GLOBALS]
        return self.events, state, *tables


class TextIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = struct.unpack_from('>166I', cls.rom, 0x213E14)
        src = (C/'src/game/generated_20AE20.c').read_text()
        start = src.index('void func_151E6964(s32 selection)')
        cls.fragment = src[src.rindex('extern u8 D_800BEAAB;', 0, start):src.index('\n}', start)+2]

    def test_linked_text(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_20AE20.c.o', FN)
        self.assertEqual(len(refs), 46)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), self.words)
        for addr, n in ((ENTRY, 664), (0x151E51EC, 288), (LOAD, 244), (FREE, 476), (ALLOC, 44)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0 if addr >= 0x15000000 else addr-0x10000000
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])

    def test_call_windows(self):
        for addr, selection in ((0x151E5264, 2), (0x151E527C, 4), (0x151E528C, 1)):
            pos = addr-0x15000000+0x2D4B0
            self.assertEqual(struct.unpack_from('>2I', self.rom, pos), (0x0D479A59, 0x24040000+selection))

    def test_guest(self):
        for args in CASES:
            vm = TextGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.words, *args), expected(*args), args)

    def test_sentinel_reads(self):
        for base in (PRIMARY, SECONDARY):
            with self.assertRaises(KeyError) as error:
                TextGuest([0., 0., 0.]).simulate(self.words, 1, 0, (1, 1), 0, 1, truncate=base)
            data = BLOCKS[1][0] if base == PRIMARY else AUX[0]
            self.assertEqual(error.exception.args[0], base+len(data)-1)

    def test_native(self):
        fixtures = []
        for args in CASES:
            events, state, first, second = expected(*args)
            fixtures.append((*args, len(events), events or [(0, 0, 0)], state,
                             len(first), first or [0], len(second)))
        source = """
typedef unsigned char u8;
typedef signed char s8;
typedef unsigned int u32;
typedef int s32;
s8 D_800E0BEA, D_800E0BD3;
u8 D_800BEAAB;
s32 D_800E0BD4, D_8008FDD8;
u8 **D_800E0BD8, **D_800E0B88;
""" + self.fragment + """
static const struct {
    int selection, previous, groups[2], mask, block, count, events[8][3];
    int state[6], n, first[4], m;
} cases[] = CASES;
static u8 blocks[2][32] = BLOCKS, aux[] = AUX;
static int sizes[2] = SIZES, offsets[80] = OFFSETS;
static u8 *a[6], *b[82];
static int k, calls, loads, allocs, failed;
static void event(int fn, int arg, int value) {
    if (calls >= cases[k].count || cases[k].events[calls][0] != fn ||
        cases[k].events[calls][1] != arg || cases[k].events[calls][2] != value) failed = 1;
    calls++;
}
void func_10004074(void *p) { event(0x10004074, (int)p, 0); }
void *func_1502B5C8(s32 *size, u32 n, ...) {
    __builtin_va_list ap;
    __builtin_va_start(ap, n);
    int id = __builtin_va_arg(ap, int);
    int group = __builtin_va_arg(ap, int);
    int index = __builtin_va_arg(ap, int);
    __builtin_va_end(ap);
    if (n != 3 || id != 28) failed = 1;
    event(0x1502B5C8, group, index);
    *size = loads ? (int)sizeof(aux)-1 : sizes[cases[k].block];
    return loads++ ? aux : blocks[cases[k].block];
}
s32 allocate_memory(s32 size, s32 type, s32 x, s32 y) {
    if (type != 1 || x || y) failed = 1;
    event(0x10003C40, size, 0);
    return (int)(allocs++ ? b : a);
}
int run(void) {
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        calls = loads = allocs = 0;
        D_800E0BEA = cases[k].groups[0];
        D_800BEAAB = cases[k].groups[1];
        D_800E0BD3 = cases[k].previous;
        D_800E0BD4 = cases[k].mask & 1 ? 11 : 0;
        D_8008FDD8 = cases[k].mask & 2 ? 12 : 0;
        D_800E0BD8 = (u8 **)13;
        D_800E0B88 = (u8 **)14;
        for (int j=0; j<6; j++) a[j] = 0;
        for (int j=0; j<82; j++) b[j] = 0;
        func_151E6964(cases[k].selection);
        if (failed || calls != cases[k].count) return 1;
        const int *s = cases[k].state;
        if (D_800BEAAB != s[0] || (u8)D_800E0BD3 != s[1]) return 2;
        u8 *base = blocks[cases[k].block];
        if (D_800E0BD4 != (cases[k].n ? (int)base : s[2])) return 3;
        if (D_8008FDD8 != (cases[k].m ? (int)aux : s[3])) return 4;
        if (D_800E0BD8 != (cases[k].n ? a : (u8 **)s[4])) return 5;
        if (D_800E0B88 != (cases[k].m ? b : (u8 **)s[5])) return 6;
        for (int j=0; j<6; j++) {
            u8 *p = j < cases[k].n ? base + (cases[k].first[j]-0x200000) : 0;
            if (a[j] != p) return 7;
        }
        for (int j=0; j<82; j++) {
            if (b[j] != (j < cases[k].m ? aux + offsets[j] : 0)) return 8;
        }
    }
    return 0;
}
"""
        source = source.replace('BLOCKS', array([list(data) for data, _ in BLOCKS]))
        source = source.replace('SIZES', array([len(data)-1 for data, _ in BLOCKS]))
        source = source.replace('AUX', array(list(AUX[0]))).replace('OFFSETS', array(AUX[1]))
        with tempfile.TemporaryDirectory() as folder:
            src, binary = Path(folder)/'index.c', Path(folder)/'index'
            src.write_text(source.replace('CASES', array(fixtures)) + START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o',
                                   str(binary)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
            self.assertEqual(subprocess.run([str(binary)], timeout=5).returncode, 0,
                             'native text index fixture failed')
