"""Verify both menu slot modes against the original instructions and native C."""
import hashlib
import itertools
import shlex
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
FN, ENTRY = 'func_151E24F0', 0x151E24F0
SLOTS, DATA, FLAGS, MARKS = 0x8008FE44, 0x800E0C00, 0x800E0BCE, 0x80087270
OUTPUT, MENU = 0x200000, 0x300000
CASES = list(itertools.product((0, 1), range(16), (
    (-1,)*4, (0, -1, -1, -1), (-1, -1, 2, -1), (2, 1, -1, -1),
    (3, 3, -1, -1), (0, 2, 1, -1), (3, 0, 2, 1)), (8,), (1,)))
CASES += list(itertools.product((0, 1), (15,), ((0, -1, -1, -1),), (7, 8), (0, -1)))


def expected(query, mask, slots, mode, enabled):
    occupied = [v for v in slots if v >= 0]
    count = len(occupied)
    ids = list(slots)+list(range(4, 17))
    data = list(range(50, 67))
    flags = [77, 88] if query else [0, 0]
    markers = [91]*4
    output = [-1]*4
    free = [i for i in range(4) if i not in occupied]
    connected = [i for i in free if mask & (1 << i)]
    if mode != 8 or not enabled or count >= 3 or not connected:
        count = 0
    elif count:
        selected = (connected if count == 1 else free)[:count]
        if query:
            output[:count] = selected
        else:
            for values in (ids, data):
                values[2*count:] = values[count:17-count]
            ids[count:2*count] = selected
            data[count:2*count] = data[:count]
            flags[:count] = range(count, 2*count)
            markers[count:2*count] = [10]*count
    return count, ids, data, flags, markers, output


class MenuGuest(DispatchGuest):
    def execute(self, w):
        op, fn, rs, rt, rd = w >> 26, w & 63, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31
        a, b = self.r[rs], self.r[rt]
        if op == 32:
            v = self.get((a+half(w)) & 0xFFFFFFFF, 1)
            self.r[rt] = ((v ^ 128)-128) & 0xFFFFFFFF
        elif op == 10:
            self.r[rt] = int(signed(a) < half(w))
        elif op == 0 and fn in (4, 36, 39, 43):
            self.r[rd] = {4: b << (a & 31), 36: a & b, 39: ~(a | b),
                          43: int(a < b)}[fn] & 0xFFFFFFFF
        else:
            super().execute(w)

    def simulate(self, code, query, mask, slots, mode, enabled):
        self.put(0x8008FDD4, MENU, 4)
        self.put(MENU+0x42, 2, 1)
        self.put(0x800AB694+20, mode, 1)
        self.put(0x800E0BEE, enabled, 1)
        self.put(0x800BE740, mask, 1)
        regions = {SLOTS: list(slots)+list(range(4, 17)), DATA: list(range(50, 67)),
                   FLAGS: [77, 88], MARKS: [91]*4, OUTPUT: [255]*16}
        for addr, values in regions.items():
            self.memory.update(enumerate(bytes(v & 255 for v in values), addr))
        self.r[4] = OUTPUT if query else 0
        saved = self.r[16:24]+self.r[28:]
        pc = 0
        for _ in range(500):
            w = code[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if w == 0x03E00008:
                self.execute(code[pc+1])
                assert self.r[16:24]+self.r[28:] == saved
                break
            if op in (1, 4, 5, 6, 20, 21):
                a = self.r[rs]
                if op == 1:
                    assert rt == 0
                    take = signed(a) < 0
                elif op == 6:
                    take = signed(a) <= 0
                else:
                    take = (a == self.r[rt]) == (op in (4, 20))
                if take or op < 20:
                    self.execute(code[pc+1])
                pc += 1+half(w) if take else 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('menu routine did not return')
        for addr, size in self.writes:
            if self.STACK-64 <= addr <= self.STACK-size:
                continue
            assert any(base <= addr <= base+len(regions[base])-size
                       for base in ([OUTPUT] if query else [SLOTS, DATA, FLAGS, MARKS]))
        result = [[(self.get(base+i, 1) ^ 128)-128 for i in range(len(regions[base]))]
                  for base in (SLOTS, DATA, FLAGS, MARKS)]
        return self.r[2], *result, [signed(self.get(OUTPUT+4*i, 4)) for i in range(4)]


class MenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = struct.unpack_from('>209I', cls.rom, 0x20F9A0)
        source = (C/'src/game/generated_20AE20.c').read_text()
        start = source.index('s32 func_151E24F0(s32 *output) {')
        cls.fragment = source[start:source.index('\n}', start)+2]

    def test_linked_function_and_callers(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_20AE20.c.o', FN)
        self.assertEqual(len(refs), 32)
        self.assertEqual(syms['D_8008FE48'], syms['D_8008FE44']+4)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), self.code)
        for addr, size in ((ENTRY, 836), (0x151ECCA8, 12)):
            off = elf_slot_offset(elf, addr, size)
            start = addr-0x15000000+0x2D4B0
            self.assertEqual(elf[off:off+size], self.rom[start:start+size])
        for pc, delay, result, offset in ((0x151E2070, 0x27A400A8, 0x00409825, 8),
                                          (0x151E2BA4, 0xAFAA0030, 0xA022FD70, 20),
                                          (0x151ECCA8, 0x27A4008C, 0x10400002, 8)):
            pos = pc-0x15000000+0x2D4B0
            self.assertEqual(struct.unpack_from('>2I', self.rom, pos), (0x0D47893C, delay))
            self.assertEqual(struct.unpack_from('>I', self.rom, pos+offset)[0], result)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x210050)[0], 0x00002025)

    def test_compiler_menu_slots(self):
        # Exercise the raw IDO register allocation before any word patches.
        target = 'build/src/game/generated_20AE20.c.o'
        plan = subprocess.check_output(['make', '--no-print-directory', '-Bn', target],
                                       cwd=C, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if '/cc -c ' in line and ' -o ' + target + '.compact ' in line]
        with tempfile.TemporaryDirectory(dir=C/'build') as folder:
            obj = Path(folder)/'menu.o'
            subprocess.run([*cmd[:-2], obj.relative_to(C), cmd[-1]], cwd=C, check=True)
            raw, refs = payload(obj, FN)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         '94a98e6ded2b9be83d82c7bdd27774d82eed07cdb675af74622de0d5bad1b577')
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        code = tuple(bound_blob(raw, refs, syms))
        self.assertEqual(len(code), 209)
        for index in (4, 5, 6, 7, 12, 15):
            self.assertEqual(code[index], self.code[index])
        for args in CASES:
            vm = MenuGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(code, *args), expected(*args), args)

    def test_retail_modes(self):
        for args in CASES:
            vm = MenuGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.code, *args), expected(*args), args)

    def test_native_menu(self):
        fixtures = [(*args, *expected(*args)) for args in CASES]
        source = """
typedef unsigned char u8;
typedef signed char s8;
typedef int s32;
#define NULL ((void *)0)
s8 menu[67], *D_8008FDD4 = menu, D_800AB694[21], D_800E0BEE;
s8 D_8008FE44[17], D_800E0C00[17], D_800E0BCE[2];
u8 D_80087270[4], D_800BE740;
""" + self.fragment + """
static const struct {
    int query, mask, slots[4], mode, enabled;
    int count, ids[17], data[17], flags[2], markers[4], output[4];
} cases[] = CASES;
int run(void) {
    for (unsigned k=0; k<sizeof(cases)/sizeof(cases[0]); k++) {
        int out[4] = {-1, -1, -1, -1};
        menu[66] = 2;
        D_800AB694[20] = cases[k].mode;
        D_800E0BEE = cases[k].enabled;
        D_800BE740 = cases[k].mask;
        D_800E0BCE[0] = 77;
        D_800E0BCE[1] = 88;
        for (int j=0; j<4; j++) D_80087270[j] = 91;
        for (int j=0; j<17; j++) {
            D_8008FE44[j] = j<4 ? cases[k].slots[j] : j;
            D_800E0C00[j] = 50+j;
        }
        if (func_151E24F0(cases[k].query ? out : NULL) != cases[k].count) return 1;
        for (int j=0; j<17; j++) {
            if (D_8008FE44[j] != cases[k].ids[j]) return 2;
            if (D_800E0C00[j] != cases[k].data[j]) return 3;
        }
        for (int j=0; j<4; j++) {
            if (out[j] != cases[k].output[j]) return 4;
            if (D_80087270[j] != cases[k].markers[j]) return 5;
        }
        for (int j=0; j<2; j++) if (D_800E0BCE[j] != cases[k].flags[j]) return 6;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as folder:
            src, binary = Path(folder)/'menu.c', Path(folder)/'menu'
            src.write_text(source.replace('CASES', array(fixtures)) + START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o',
                                   str(binary)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
            self.assertEqual(subprocess.run([str(binary)], timeout=5).returncode, 0,
                             'native menu fixture failed')
