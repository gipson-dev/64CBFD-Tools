"""Compare the HUD dispatcher with retail instructions and native SDK commands."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, CURSOR = 0x1508FD38, 0x120000
ALT, TIMER, GRID, MOTION = 0x150918EC, 0x150938BC, 0x15093B58, 0x150900F0
RELEASE, FIRST, SECOND, THIRD, LAST = 0x1518CA04, 0x150911F4, 0x15094F40, 0x15090630, 0x15096934
CASES = [(mode, timer, scale, motion, bank, limit)
         for mode in (0, 1, 2, 3) for timer in (0, 1) for scale in (0, 1, 0.75, 1.5)
         for motion in (0, 1, 2) for bank, limit in ((0, 2), (0, 3), (1, 3), (1, 7), (0, 8), (0, 10), (1, 14))]


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


class HudGuest(CameraRibbonOracle):
    def __init__(self, code, case):
        mode, timer, scale, motion, bank, limit = case
        memory = {}
        for addr, size in ((STACK-176, 208), (CURSOR-64, 256), (0x800be9c8, 8)):
            memory.update(dict.fromkeys(range(addr, addr+size), 0x5a))
        params = [(0x800be9f0, 0x1d if mode == 1 else 0x1c, 4), (0x800d2454, 0xabcd, 2),
                  (0x800be616, int(mode == 2), 1), (0x800d2458, timer, 1),
                  (0x800c35ea, 1 if mode == 3 else 2, 1), (0x8008cd00, int(bool(scale)), 1),
                  (0x8008fe1c, bits(scale), 4), (0x800d2428, bits(-11.5 if motion == 1 else -12), 4),
                  (0x8009dcb4, 0xfff4, 2), (0x800d2588, 45 if motion else 0, 4),
                  (0x800be9c0, bank, 1), (0x800be9c8, CURSOR, 4),
                  (0x800be9cc, CURSOR-32, 4), (0x800beba4, limit, 4)]
        for addr, _, size in params:
            memory.update(dict.fromkeys(range(addr, addr+size), 0))
        super().__init__(code, memory, entry=ENTRY, args=(CURSOR,))
        for addr, value, size in params:
            self.put(addr, value, size)
        self.events.clear()

    def execute(self, word):
        if word >> 21 == 0x230 and word & 63 == 50:  # c.eq.s
            self.condition = floating(self.f[word >> 11 & 31]) == floating(self.f[word >> 16 & 31])
        elif word >> 26 == 0 and word & 63 in (3, 42):  # sra, slt
            a, b = [self.r[word >> shift & 31] for shift in (21, 16)]
            a, b = [(v ^ 0x80000000) - 0x80000000 for v in (a, b)]
            v = b >> (word >> 6 & 31) if word & 63 == 3 else int(a < b)
            self.r[word >> 11 & 31] = v & 0xffffffff
        else:
            super().execute(word)

    def record_call(self, target):
        args = self.arguments(5 if target == GRID else 2 if target == MOTION else 1)
        if target == GRID:
            p, step, coords, width, flag = args
            assert coords == STACK-0x90+0x3c
            args = (p, step, width, flag, *(self.get(coords+2*i, 2) for i in range(33)))
        self.calls.append((target, *args))

    def hook(self, target):
        p = self.r[4]
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xbad00000+r
        self.f[:20] = [0xbad00000]*20
        if target != RELEASE:
            self.r[2] = p+8


class HudDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 238)

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_1508FD38'], ENTRY)
        for pc, n in ((ENTRY, 238), (0x150198fc, 175), (TIMER, 167), (RELEASE, 31),
                      (SECOND, 12), (LAST, 15)):
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        self.assertEqual(words(self.rom, 0x15019b68, 3), [0x0d423f4e, 0x00402025, 0x00408025])
        data, refs = payload(C/'build/src/game_BC510.c.o', 'func_1508FD38')
        self.assertEqual(len(refs), 45)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_1508FD38' for r in csv.DictReader(ledger)))

    def test_paths(self):
        visited = set()
        for case in CASES:
            mode, timer, scale, motion, bank, limit = case
            guest = HudGuest(self.code, case).run()
            visited.update(guest.visits)
            expected, p = [], CURSOR
            commands = [0x5a5a5a5a]*8
            if mode != 1:
                commands[2:6] = [0xdb0e0000, 0xabcd, 0xda380007, 0x800d23d0]
                p += 16
                if mode == 2:
                    expected.append((ALT, p))
                    p += 8
                elif timer:
                    expected.append((TIMER, p))
                    p += 8
                if mode == 0:
                    if scale:
                        expected.append((GRID, p, int(1024/scale), 0x2c30, 1,
                                         *(int(i*scale) for i in range(33))))
                        p += 8
                    if motion == 1:
                        expected.append((MOTION, p, 0))
                        p += 8
                    elif motion == 2:
                        expected.append((RELEASE, 0xb8))
                    for target in (FIRST, SECOND, THIRD, LAST):
                        expected.append((target, p))
                        p += 8
                if mode != 3 and (p-CURSOR)//8 + 4*bank > limit:
                    p = CURSOR
            self.assertEqual(guest.r[2], p, case)
            self.assertEqual(guest.calls, expected, case)
            self.assertEqual([guest.get(CURSOR+i, 4) for i in range(-8, 24, 4)], commands)
            self.assertEqual(guest.get(0x800d2588, 4), 45 if motion and (mode or motion == 1) else 0)
        active = {(pc-ENTRY)//4 for pc in visited}
        # 110 is a likely delay slot on a loop entered with i = 1.
        # 163 and 232 are duplicate stores/moves bypassed by branches.
        self.assertEqual(active, set(range(238))-{110, 163, 232})

    def test_native(self):
        owner = (C/'src/game_BC510.c').read_text()
        start = owner.index('Gfx *func_1508FD38(')
        fragment = owner[start:owner.index('\n}', start)+2]
        rows = []
        for case in CASES:
            guest = HudGuest(self.code, case).run()
            trace = [v for call in guest.calls for v in call]
            rows.append('{%d,%d,%s,%d,%d,%d,%d,%d,%d,{%s},{%s}}' %
                        (*case, len(trace), (guest.r[2]-CURSOR)//8, guest.get(0x800d2588, 4),
                         ','.join(map(str, trace)) or '0',
                         ','.join(str(guest.get(CURSOR+i, 4)) for i in range(-8, 24, 4))))
        source = """
#include <ultra64.h>
extern Mtx D_800D23D0;
u16 D_800D2454=0xabcd;
s32 D_800BE9F0, D_800BEBA4, D_800D2588;
u8 D_800BE616, D_800D2458, D_800C35EA, D_800BE9C0, D_8008CD00;
f32 D_8008FE1C, D_800D2428[3];
s16 D_8009DCB4[3]={-12};
Gfx *D_800BE9C8[2];
static Gfx out[32];
static const struct Case {
    s32 mode, timer;
    f32 scale;
    s32 motion, bank, limit, n, count, state;
    u32 trace[64], words[8];
} cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed;
static void check(u32 value) {
    if(pos>=row->n || row->trace[pos++]!=value) failed=1;
}
static Gfx *advance(u32 fn, Gfx *p) {
    check(fn); check(0x120000+(u32)p-(u32)(out+8)); return p+1;
}
s32 func_150918EC(Gfx *p) {return (s32)advance(0x150918ec,p);}
Gfx *func_150938BC(Gfx *p) {return advance(0x150938bc,p);}
s32 func_15093B58(Gfx *p,s32 step,s16 *coords,s32 width,s32 flag) {
    p=advance(0x15093b58,p); check(step); check(width); check(flag);
    for(int i=0;i<33;i++) check(coords[i]);
    return (s32)p;
}
s32 func_150900F0(Gfx *p,s32 mode) {
    p=advance(0x150900f0,p); check(mode); return (s32)p;
}
void func_1518CA04(s32 id) {check(0x1518ca04); check(id);}
s32 func_150911F4(Gfx *p) {return (s32)advance(0x150911f4,p);}
u32 *func_15094F40(u32 *p) {return (u32 *)advance(0x15094f40,(Gfx *)p);}
s32 func_15090630(Gfx *p) {return (s32)advance(0x15090630,p);}
u8 *func_15096934(u8 *p) {return (u8 *)advance(0x15096934,(Gfx *)p);}
""" + fragment + """
static int run(void) {
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        for(int i=0;i<32;i++) out[i].words.w0=out[i].words.w1=0x5a5a5a5a;
        pos=failed=0;
        D_800BE9F0=row->mode==1?0x1d:0x1c; D_800BE616=row->mode==2;
        D_800C35EA=row->mode==3?1:2; D_800D2458=row->timer;
        D_8008CD00=row->scale!=0; D_8008FE1C=row->scale;
        D_800D2428[0]=row->motion==1?-11.5f:-12.0f; D_800D2588=row->motion?45:0;
        D_800BE9C0=row->bank; D_800BEBA4=row->limit;
        D_800BE9C8[0]=out+8; D_800BE9C8[1]=out+4;
        if(func_1508FD38(out+8)!=out+8+row->count || failed || pos!=row->n) return 1;
        if(D_800D2588!=row->state) return 1;
        for(int i=0;i<4;i++) {
            if(out[7+i].words.w0!=row->words[2*i] || out[7+i].words.w1!=row->words[2*i+1]) return 1;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'hud.c', Path(temp)/'hud'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-Wl,--defsym,D_800D23D0=0x800d23d0',
                                        str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
