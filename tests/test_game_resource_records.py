"""Validate the float-record loader against the original instructions and ABI."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating, signed
from tools.tests.test_game_look_at_match import MatrixGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN, ENTRY = 'func_15004FE0', 0x15004FE0
LOAD, ALLOCATE, FREE = 0x1502B7F0, 0x10003C40, 0x10004074
INPUT, OUTPUT, TABLE, COUNT = 0x200000, 0x300000, 0x800C6650, 0x800C6654
RECORDS = [(1.75, -2.75, 32767., -3.5, 0.75, -4.9),
           (-31000., 123.5, -32768., 100.25, -123.25, 16.),
           (-0., -1., 0., 32767., 42., 999.5),
           (42.375, 3.75, -27.25, -0.75, 14.125, 0.)]


def single(value):
    return floating(bits(value))


def converted(row):
    x, y, z, radius, extra, tail = map(single, row)
    square = min(int(single(radius*radius)), 0xFFFFFFFF)
    values = [x, y, z, 0, square, extra, single(x+radius), single(x-radius), tail]
    return [int(x) & (0xFFFFFFFF if i == 4 else 65535) for i, x in enumerate(values)]


class ResourceGuest(MatrixGuest):
    """Extend the sparse machine with DIVU and the conversion's FCSR operations."""

    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        rd, fd, fn = w >> 11 & 31, w >> 6 & 31, w & 63
        if op == 0 and fn == 27:
            self.lo, self.hi = divmod(self.r[rs], self.r[rt])
        elif op == 17 and rs in (2, 6):
            assert rd == 31
            if rs == 2:
                self.r[rt] = self.control
            else:
                self.control = self.r[rt]
        elif (op, rs, fn) in ((17, 16, 13), (17, 16, 36)):
            value = int(floating(self.f[rd]))
            if fn == 36:
                assert self.control & 3 == 1
                if not -(1 << 31) <= value < (1 << 31):
                    self.control |= 0x40
            self.f[fd] = value & 0xFFFFFFFF
        else:
            super().execute(w)

    def call(self, target):
        sp = self.STACK-56
        assert self.r[29] == sp
        if target == LOAD:
            assert self.r[4:8] == [sp+52, 3, 12, self.level]
            assert self.get(sp+16, 4) == 3 and self.get(sp+52, 4) == 0
            self.put(sp+52, self.source, 4)
            result = self.size
        elif target == ALLOCATE:
            assert self.r[4:8] == [self.size//24*20, 1, 1, 0]
            assert self.get(COUNT, 4) == 99 and self.get(TABLE, 4) == 123
            result = self.output
        else:
            assert target == FREE and self.r[4] == self.source and self.source
            assert self.get(COUNT, 4) == self.size//24
            assert self.get(TABLE, 4) == self.output
            assert self.public_writes() == self.expected_writes
            result = 0xBADCAFE
        self.events.append(target)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAD00000+i
        self.f[:20] = [0xDEADC0DE]*20
        self.r[2] = result

    def public_writes(self):
        return [(a, n) for a, n in self.writes if not self.STACK-56 <= a <= self.STACK-n]

    def simulate(self, code, level, size, rows, present=True, output=OUTPUT):
        self.source = INPUT if present else 0
        self.size, self.output, self.level = size, output, level & 0xFFFFFFFF
        self.r[4] = self.level
        self.control = 0x1000002
        self.put(COUNT, 99, 4)
        self.put(TABLE, 123, 4)
        self.expected_writes = [(TABLE, 4), (COUNT, 4)]
        for i, row in enumerate(rows):
            for j, x in enumerate(row):
                self.put(INPUT+24*i+4*j, bits(x), 4)
            for offset in (0, 2, 4, 6, 8, 12, 14, 16, 18):
                self.expected_writes.append((output+20*i+offset, 4 if offset == 8 else 2))
        pc = 0
        for _ in range(1000):
            self.visits.add(pc)
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 6, 7, 20):
                a, b = self.r[rs], self.r[rt]
                take = {1: signed(a) < 0, 4: a == b, 5: a != b, 6: signed(a) <= 0,
                        7: signed(a) > 0, 20: a == b}[op]
                if take or op != 20:
                    self.visits.add(pc+1)
                    self.execute(code[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(code[pc+1])
                if op != 3:
                    break
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('resource conversion did not return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        assert self.control == 0x1000002 and self.saved == self.f[20:]
        assert self.events == [LOAD, ALLOCATE] + ([FREE] if present else [])
        assert self.public_writes() == self.expected_writes
        assert self.get(COUNT, 4) == self.r[2] == size//24 == len(rows)
        assert self.get(TABLE, 4) == output
        for i, row in enumerate(rows):
            block = bytes(self.get(output+20*i+j, 1) for j in range(20))
            assert list(struct.unpack('>4HI4H', block)) == converted(row)
        return self.visits


class ResourceRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>164I', cls.rom, 0x32490)
        source = (C/'src/game_32490.c').read_text()
        types = (C/'include/structs.h').read_text()
        start = types.rindex('typedef struct {', 0, types.index('} struct160;'))
        cls.fragment = '#include <ultra64.h>\n#include <stdarg.h>\n'
        cls.fragment += types[start:types.index('} struct161;')+len('} struct161;')]
        cls.fragment += """
struct160 *D_800C6650;
s32 D_800C6654;
u32 func_1502B7F0(void **output, u32 depth, ...);
void func_10004074(void *);
"""
        cls.fragment += source[source.index('s32 allocate_memory('):]

    def test_linked_slot_and_bindings(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        data, refs = payload(C/'build/src/game_32490.c.o', FN)
        self.assertEqual(len(refs), 7)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.gold[:161])
        self.assertEqual(self.gold[161:], (0, 0, 0))
        for address, size in [(ENTRY, 656), (0x1500E470, 336), (LOAD, 240),
                              (ALLOCATE, 44), (FREE, 476)]:
            pos = elf_slot_offset(elf, address, size)
            rom = address-0x15000000+0x2D4B0 if address >= 0x15000000 else address-0x10000000
            self.assertEqual(elf[pos:pos+size], self.rom[rom:rom+size])

    def test_guest_records_and_unsigned_retry(self):
        visits = set()
        for level, count, remainder in itertools.product((-1, 0, 57, 0x7FFFFFFF), range(5), range(24)):
            vm = ResourceGuest([0., 0., 0.])
            visits.update(vm.simulate(self.gold, level, count*24+remainder, RECORDS[:count]))
        vm = ResourceGuest([0., 0., 0.])
        visits.update(vm.simulate(self.gold, 0, 0, [], present=False, output=0))
        # Out-of-range halfword conversions are guest-only. The larger radii
        # exercise the unsigned retry and its invalid-conversion fallback.
        for radius in (46340., 46341., 65535., 65536., -80000.):
            vm = ResourceGuest([0., 0., 0.])
            visits.update(vm.simulate(self.gold, 7, 24, [(0., 0., 0., radius, 0., 0.)]))
        # The unconditional branch at word 96 executes word 97 in its delay
        # slot. The other path targets word 99 directly, skipping word 98.
        self.assertEqual(self.gold[96:99], (0x10000005, 0x240FFFFF, 0x440F3000))
        self.assertEqual(set(range(161))-visits, {98})

    def test_absent_buffer_fault_prefix(self):
        # Trap the first invalid guest access. Never dereference null in C.
        class TrappedGuest(ResourceGuest):
            def execute(self, w):
                if w >> 26 in (49, 41):
                    address = (self.r[w >> 21 & 31] + (w & 65535)) & 0xFFFFFFFF
                    if address == 0:
                        raise MemoryError(w >> 26)
                super().execute(w)

        for present, output, opcode in [(True, 0, 41), (False, OUTPUT, 49)]:
            vm = TrappedGuest([0., 0., 0.])
            with self.assertRaises(MemoryError) as trap:
                vm.simulate(self.gold, 57, 24, RECORDS[:1], present, output)
            self.assertEqual(trap.exception.args, (opcode,))
            self.assertEqual(vm.events, [LOAD, ALLOCATE])
            self.assertEqual(vm.public_writes(), [(TABLE, 4), (COUNT, 4)])
            self.assertEqual((vm.get(TABLE, 4), vm.get(COUNT, 4)), (output, 1))

    def test_native_records(self):
        rows = ',\n'.join('{' + ','.join(map(str, row)) + '}' for row in RECORDS)
        want = ',\n'.join('{' + ','.join(map(str, converted(row))) + '}' for row in RECORDS)
        fixture = self.fragment + """
static struct161 input[4] = {ROWS};
static const u32 expected[4][9] = {EXPECTED};
static struct160 output[6];
static s32 level, step, error, present;
static u32 size;
_Static_assert(sizeof(struct160) == 20 && sizeof(struct161) == 24, "record sizes");

u32 func_1502B7F0(void **result, u32 depth, ...) {
    va_list ap;
    va_start(ap, depth);
    if (step++ || *result || depth != 3 || va_arg(ap, int) != 12 ||
        va_arg(ap, int) != level || va_arg(ap, int) != 3) error = 1;
    va_end(ap);
    *result = present ? input : 0;
    return size;
}

s32 allocate_memory(s32 bytes, s32 color, s32 side, s32 flags) {
    if (step++ != 1 || (u32)bytes != size/24*20 || color != 1 || side != 1 || flags) error = 2;
    if (D_800C6654 != -1 || D_800C6650) error = 3;
    return present ? (s32)(output+1) : 0;
}

void func_10004074(void *p) {
    if (step++ != 2 || p != input || D_800C6650 != output+1 || (u32)D_800C6654 != size/24) error = 4;
}

int run(void) {
    const s32 levels[] = {-1, 0, 57, 0x7FFFFFFF};
    for (int l = 0; l < 4; ++l) for (int k = -1; k < 120; ++k) {
        level = levels[l];
        present = k >= 0;
        size = present ? k : 0;
        step = 0;
        D_800C6654 = -1;
        D_800C6650 = 0;
        for (unsigned i = 0; i < sizeof(output); ++i) ((u8 *)output)[i] = 0xA5;
        int result = func_15004FE0(level);
        if (error) return error;
        if (step != 2+present || (u32)result != size/24 || D_800C6654 != result) return 5;
        if (D_800C6650 != (present ? output+1 : 0)) return 6;
        for (unsigned i = 0; i < sizeof(output); ++i)
            if ((i < 20 || i >= 20*(size/24+1)) && ((u8 *)output)[i] != 0xA5) return 7;
        for (int i = 0; i < result; ++i) {
            struct160 *p = &output[i+1];
            u32 actual[] = {(u16)p->unk0, (u16)p->unk2, (u16)p->unk4, (u16)p->unk6, p->unk8,
                            (u16)p->unkC, (u16)p->unkE, (u16)p->unk10, (u16)p->unk12};
            for (int j = 0; j < 9; ++j) if (actual[j] != expected[i][j]) return 8+j;
        }
    }
    return 0;
}
"""
        src = self.path/'native.c'
        src.write_text(fixture.replace('ROWS', rows).replace('EXPECTED', want) + START)
        binary = self.path/'native'
        proc = subprocess.run([*native_command('-O2'), '-fno-strict-aliasing', '-mstackrealign',
                               str(src), '-o', str(binary)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=10)
        self.assertEqual(result.returncode, 0, 'native record fixture failed')
