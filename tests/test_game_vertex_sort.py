"""Exercise the retail 14-byte record partitioner, including both recursive calls."""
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
from tools.tests.test_game_channel_dispatch import DispatchGuest, array
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY = 'func_1517B89C', 0x1517B89C
BUFFER, AXIS, RECORDS = 0x200000, 0x8008CEB4, 0x800DDD18
STARTUP, UPDATE = 0x1500C0FC, 0x1517BCFC
CASES = [(0, 0, -1, ()), (1, 0, 0, (3,)), (0, 2, 1, (2, 1, 0))]
for mode in (0, 1, -1):
    for values in [(-32768, 32767), (32767, -32768), (7,)*6, tuple(range(8)),
                   tuple(reversed(range(8))), (7, 1, 5, 2, 0, 7, -1, -20, 3, 1),
                   *itertools.permutations((-3, 0, 2, 9))]:
        CASES.append((mode, 0, len(values)-1, values))
        CASES.append((mode, 1, len(values)-2, values))


def records(values):
    # Distinct payload bytes make the exact order of ties observable.
    return b''.join(struct.pack('>hhh8B', x, i-92, values[-1-i],
                                *(17*i+j for j in range(8))) for i, x in enumerate(values))


class SortGuest(DispatchGuest):
    """Add big-endian unaligned transfers and follow self calls in the retail code."""

    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op not in (34, 38, 42, 46):
            return super().execute(w)
        address = (self.r[rs]+half(w)) & 0xFFFFFFFF
        offset = address & 3
        left = op in (34, 42)
        start = address if left else address-offset
        size = 4-offset if left else 1+offset
        shift = 8*offset if left else 0
        if op in (34, 38):
            mask = ((1 << (size*8))-1) << shift
            self.r[rt] = (self.r[rt] & ~mask) | (self.get(start, size) << shift)
        else:
            self.put(start, self.r[rt] >> shift, size)
            self.writes.append((start, size))

    def run_sort(self, code, mode, first, last, data, pc=ENTRY):
        self.memory.update(enumerate(data, BUFFER))
        self.put(AXIS, mode, 4)
        self.put(RECORDS, BUFFER, 4)
        self.r[4:6] = [first & 0xFFFFFFFF, last & 0xFFFFFFFF]
        stop = self.r[31]
        if pc == STARTUP:
            self.r[3] = last+1
            stop = STARTUP+20
        elif pc == UPDATE:
            self.r[22] = last & 0xFFFFFFFF
            self.put(self.STACK+180, first, 4)
            stop = UPDATE+48
        frames = []
        for _ in range(30000):
            if pc == stop:
                assert not frames and self.r[29] == self.STACK
                break
            if pc == ENTRY:
                lo, hi = map(signed, self.r[4:6])
                self.events.append((lo, hi))
                assert self.r[29] == self.STACK-104*len(frames)
                frames.append((self.r[16:24], self.r[28:]))
            self.visits.add(pc)
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (4, 5, 20, 21):
                take = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                if take or op < 20:
                    self.execute(code[pc+4])
                pc += 4+half(w)*4 if take else 8
            elif op == 3 or w == 0x03E00008:
                if op == 3:
                    target = 0x10000000 | (w & 0x3FFFFFF) << 2
                    assert target == ENTRY
                    self.r[31] = pc+8
                else:
                    target = self.r[31]
                self.execute(code[pc+4])
                if op != 3:
                    assert frames.pop() == (self.r[16:24], self.r[28:])
                pc = target
            else:
                self.execute(w)
                pc += 4
        else:
            raise AssertionError('sort exceeded its instruction budget')
        for addr, width in self.writes:
            if self.STACK-104*16 <= addr <= self.STACK-width:
                continue
            if ((stop == UPDATE+48 and addr == self.STACK+100) or
                    (stop in (STARTUP+20, UPDATE+48) and addr == AXIS)):
                continue
            assert BUFFER+14*(first if stop == 0xDEAD0000 else 0) <= addr <= BUFFER+14*(last+1)-width
        return bytes(self.memory[BUFFER+i] for i in range(len(data)))


class VertexSortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.path = Path(temp.name)
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = {}
        for a, n in ((ENTRY, 196), (STARTUP, 5), (UPDATE, 12)):
            words = struct.unpack_from(f'>{n}I', cls.rom, a-0x15000000+0x2D4B0)
            cls.code.update(zip(range(a, a+4*n, 4), words))
        src = (C/'src/game/generated_1A89B0.c').read_text()
        end = src.index('} PositionRecord1A89B0;')+len('} PositionRecord1A89B0;')
        cls.record = src[src.rindex('typedef struct {', 0, end):end]
        start = src.index('void func_1517B89C(s32 first, s32 last) {')
        cls.fragment = src[start:src.index('\n}', start)+2]
        cls.rows = []
        for mode, first, last, values in CASES:
            data = records(values)
            vm = SortGuest([0., 0., 0.])
            result = vm.run_sort(cls.code, mode, first, last, data)
            cls.rows.append((data, result, vm.events))

    def test_linked_sort(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_1A89B0.c.o', FN)
        self.assertEqual(len(refs), 6)
        self.assertEqual(bound_blob(raw, refs, syms), [self.code[ENTRY+4*i] for i in range(196)])
        for address, size in ((ENTRY, 784), (STARTUP, 20)):
            offset = elf_slot_offset(elf, address, size)
            start = address-0x15000000+0x2D4B0
            self.assertEqual(elf[offset:offset+size], self.rom[start:start+size])

    def test_retail_partition(self):
        for (mode, first, last, _), (before, after, calls) in zip(CASES, self.rows):
            self.assertEqual(calls[0], (first, last))
            if first >= last:
                self.assertEqual(after, before)
                self.assertEqual(len(calls), 1)
                continue
            lo, hi = 14*first, 14*(last+1)
            self.assertEqual(after[:lo]+after[hi:], before[:lo]+before[hi:])

            def for_data(buf):
                return [buf[j:j+14] for j in range(lo, hi, 14)]

            self.assertCountEqual(for_data(before), for_data(after))
            keys = [struct.unpack_from('>h', row, 4 if mode else 0)[0] for row in for_data(after)]
            self.assertEqual(keys, sorted(keys))
            self.assertLessEqual(len(calls), 2*len(keys)-1)

    def test_original_call_windows(self):
        data = records((9, -1, 2, 9, -32))
        for start, mode, axis in [(STARTUP, 1, 0), (UPDATE, 0, 1), (UPDATE, 1, 0)]:
            vm = SortGuest([0., 0., 0.])
            expected = SortGuest([0., 0., 0.]).run_sort(self.code, axis, 0, 4, data)
            result = vm.run_sort(self.code, mode, axis, 4, data, start)
            self.assertEqual(vm.get(AXIS, 4), axis)
            self.assertEqual(vm.events[0], (0, 4))
            self.assertEqual(result, expected)
        vm = SortGuest([0., 0., 0.])
        self.assertEqual(vm.run_sort(self.code, 1, 1, 4, data, UPDATE), data)
        self.assertEqual(vm.events, [])

    def test_truncated_record_fault_prefix(self):
        data = records((2, 1))
        for cut, copied in [(14, 0), (17, 0), (27, 12)]:
            vm = SortGuest([0., 0., 0.])
            with self.assertRaises(KeyError) as fault:
                vm.run_sort(self.code, 0, 0, 1, data[:cut])
            self.assertEqual(fault.exception.args, (BUFFER+cut,))
            prefix = bytes(vm.memory[BUFFER+i] for i in range(cut))
            self.assertEqual(prefix, data[14:14+copied]+data[copied:cut])
            self.assertEqual(vm.events, [(0, 1)])

    def test_native_sort(self):
        fixtures = []
        for (mode, first, last, _), (data, result, _) in zip(CASES, self.rows):
            fixtures.append((mode, first, last, len(data), list(data) or [0], list(result) or [0]))
        source = """
typedef unsigned char u8;
typedef signed char s8;
typedef signed short s16;
typedef int s32;
""" + self.record + """
PositionRecord1A89B0 *D_800DDD18;
s32 D_8008CEB4;
""" + self.fragment + """
static const struct {
    int mode, first, last, size;
    u8 input[140], output[140];
} cases[] = CASES;

int run(void) {
    PositionRecord1A89B0 storage[12];
    u8 *bytes = (u8 *)storage;
    if (sizeof(storage[0]) != 14) return 1;
    for (unsigned k=0; k<sizeof(cases)/sizeof(cases[0]); k++) {
        int n = cases[k].size;
        D_800DDD18 = storage+1;
        D_8008CEB4 = cases[k].mode;
        for (int i=0; i<168; i++) bytes[i] = 0xA5;
        for (int i=0; i<n; i++) {
            int j = i%14 < 6 ? i^1 : i;
            bytes[14+i] = cases[k].input[j];
        }
        func_1517B89C(cases[k].first, cases[k].last);
        for (int i=0; i<n; i++) {
            int j = i%14 < 6 ? i^1 : i;
            if (bytes[14+i] != cases[k].output[j]) return 2;
        }
        for (int i=0; i<14; i++) if (bytes[i] != 0xA5 || bytes[14+n+i] != 0xA5) return 3;
    }
    return 0;
}
"""
        src, binary = self.path/'sort.c', self.path/'sort'
        src.write_text(source.replace('CASES', array(fixtures)) + START)
        proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(binary)],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=5)
        self.assertEqual(result.returncode, 0, 'native sort fixture failed')
