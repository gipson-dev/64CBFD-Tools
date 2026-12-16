"""Check the four-digit timer against retail o32 code and native SDK macros."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, CURSOR = 0x150938BC, 0x120000
LOAD, TRANSLATE = 0x1510D0EC, 0x150A7D00
TIMER, BANK, BASE, LIST = 0x800D2450, 0x800BE9C0, 0x800D244C, 0x800D2448
TIMES = (0, 29, 30, 299, 300, 1799, 1800, 17999, 18000, 179999, 180000,
         123456, -30, -1830, -2147483648, 2147483647)
CASES = [(t, bank, fail, t) for t in TIMES for bank in (0, 1) for fail in range(5)]
CASES += [(1799, 0, 0, 1800), (1800, 1, 0, 1799), (123456, 1, 0, -72300)]


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


def signed(x):
    return (x ^ 0x80000000) - 0x80000000


class TimerGuest(CameraRibbonOracle):
    def __init__(self, code, case):
        ticks, self.bank, self.fail, self.reload_ticks = case
        memory = {}
        for addr, size in ((STACK-96, 128), (CURSOR-8, 64), (LIST, 12), (BANK, 1)):
            memory.update(dict.fromkeys(range(addr, addr+size), 0x5a))
        super().__init__(code, memory, entry=ENTRY, args=(CURSOR,))
        self.put(TIMER, ticks & 0xffffffff, 4)
        self.put(BANK, self.bank, 1)
        self.put(BASE, 0x240000, 4)
        self.put(LIST, 0x280000, 4)
        self.events.clear()

    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 26:  # div with positive constant divisor
            a, b = signed(self.r[word >> 21 & 31]), signed(self.r[word >> 16 & 31])
            assert b in (10, 30, 60)
            q = abs(a) // b * (-1 if a < 0 else 1)
            self.lo, self.hi = q & 0xffffffff, (a - q*b) & 0xffffffff
        elif word >> 26 == 0 and word & 63 == 16:  # mfhi
            self.r[word >> 11 & 31] = self.hi
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append((target, *self.arguments(4)))

    def hook(self, target):
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xbad00000 + reg
        self.f[:20] = [0xbad00000]*20
        self.lo = self.hi = 0xbad00000
        if target == LOAD:
            i = len(self.calls)
            if i == 2:
                self.put(TIMER, self.reload_ticks & 0xffffffff, 4)
            self.r[2] = 0x80000000 if i == self.fail else 0x81000000+i*256
        else:
            assert target == TRANSLATE
            self.put(BANK, self.bank ^ 1, 1)
            self.put(BASE, 0x260000, 4)
            self.put(LIST, 0x290000, 4)

    def output(self):
        return [self.get(CURSOR+i, 4) for i in range(-8, 56, 4)]


class TimerDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 167)

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_150938BC'], ENTRY)
        self.assertEqual(syms['D_11AD'], 0x11ad)
        for pc, n in ((ENTRY, 167), (LOAD, 162), (TRANSLATE, 40)):
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        # The caller is still a stub. Check the cursor pass and return in retail.
        self.assertEqual(words(self.rom, 0x1508fe20, 3), [0x0d424e2f, 0x02002025, 0x00408025])
        data, refs = payload(C/'build/src/game_BC510.c.o', 'func_150938BC')
        self.assertEqual(len(refs), 12)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_150938BC' for r in csv.DictReader(ledger)))

    def test_paths(self):
        visited = set()
        for case in CASES:
            ticks, bank, fail, new_ticks = case
            guest = TimerGuest(self.code, case).run()
            visited.update(guest.visits)
            calls, commands = [], []
            for i in range(1, 5):
                t = ticks if i <= 2 else new_ticks
                value = abs(t)//30 % 60 if i <= 2 else abs(t)//1800
                digit = value//(1 if i % 2 else 10) % 10
                calls.append((LOAD, 0x11ad + (-digit if t < 0 else digit), 0, 3, 0))
                if i == fail:
                    break
                commands.extend([0xdb060000 + 4*(5-i), 0x81000000+i*256])
            if not fail:
                calls.append((TRANSLATE, 0x240000 + bank*64, bits(120), bits(129), bits(-303)))
                commands.extend([0xda380003, 0x260000 + (bank ^ 1)*64, 0xde000000, 0x290000])
            self.assertEqual(guest.calls, calls, case)
            self.assertEqual(guest.r[2], CURSOR + 4*len(commands))
            expected = [0x5a5a5a5a]*16
            expected[2:2+len(commands)] = commands
            self.assertEqual(guest.output(), expected)
        # Each positive divisor bypasses the zero and signed overflow traps.
        traps = {i+d for i in (24, 36, 49, 79, 90, 102) for d in (0, 4, 5, 6)}
        self.assertEqual({(pc-ENTRY)//4 for pc in visited}, set(range(167))-traps)

    def test_native(self):
        owner = (C/'src/game_BC510.c').read_text()
        start = owner.index('extern s32 D_800D2450;')
        fragment = owner[start:owner.index('\n}', owner.index('Gfx *func_150938BC(', start))+2]
        rows = []
        for case in CASES:
            guest = TimerGuest(self.code, case).run()
            trace = [v for call in guest.calls for v in call]
            rows.append('{%d,%d,%d,%d,%d,%d,{%s},{%s}}' %
                        (*case, len(trace), (guest.r[2]-CURSOR)//8,
                         ','.join(map(str, trace)), ','.join(map(str, guest.output()))))
        source = """
#include <ultra64.h>
u32 func_1510D0EC(s32, s32 *, s32, s32);
s32 D_800D2450, D_800D2448, D_800D244C;
u8 D_800BE9C0;
""" + fragment + """
static const struct Case {
    s32 ticks, bank, fail, reload, n, count;
    u32 trace[25], words[16];
} cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed, loads;
static void check(u32 value) {
    if(pos>=row->n || row->trace[pos++]!=value) failed=1;
}
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    check(0x1510d0ec); check(id); check((u32)extent); check(priority); check(retain);
    if(++loads==2) D_800D2450=row->reload;
    return loads==row->fail ? 0x80000000 : 0x81000000+loads*256;
}
void func_150A7D00(volatile s16 *p, f32 x, f32 y, f32 z) {
    union { f32 f; u32 u; } v;
    check(0x150a7d00); check((u32)p);
    v.f=x; check(v.u); v.f=y; check(v.u); v.f=z; check(v.u);
    D_800BE9C0^=1; D_800D244C=0x260000; D_800D2448=0x290000;
}
static int run(void) {
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        Gfx out[8];
        for(int i=0;i<8;i++) out[i].words.w0=out[i].words.w1=0x5a5a5a5a;
        pos=failed=loads=0;
        D_800BE9C0=row->bank; D_800D2450=row->ticks;
        D_800D244C=0x240000; D_800D2448=0x280000;
        if(func_150938BC(out+1)!=out+1+row->count || failed || pos!=row->n) return 1;
        for(int i=0;i<8;i++) {
            if(out[i].words.w0!=row->words[2*i] || out[i].words.w1!=row->words[2*i+1]) return 1;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'timer.c', Path(temp)/'timer'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-Wl,--defsym,D_11AD=0x11ad',
                                        str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
