"""Exercise the three-word resource masks and signed overlap comparisons."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, ALLOC, TRIG, BOUNDS, CLEAR, SHIFT = 0x15017B20, 0x10003C40, 0x150A0D14, 0x15017FA4, 0x100226F0, 0x100268A4
BASE, FIRST, SECOND = 0x800D309C, 0x800D30A0, 0x800D30B8
RECORDS, BOXES = 0x110000, 0x120000
WIDTH = {ALLOC: 4, TRIG: 1, BOUNDS: 2, CLEAR: 2, SHIFT: 4}
MASK = (1 << 64)-1
INTERVALS = [(-5, 5), (-5, 5), (-10, -5), (5, 10), (-7, 2), (2, 8), (0, 0),
             (-32768, 32767), (5, -2), (-4, 4), (3, 3), (11, 18)]


def fixtures():
    yield []
    for flags in range(4):
        for options in (0, 4, 8, 12):
            yield [(flags | 0xfc, options | 0x80, (-1, 1)*3)]
    for axis in range(3):
        rows = []
        for i, pair in enumerate(INTERVALS):
            limits = [(-4, 4)]*3
            limits[axis] = pair
            rows.append((i % 3, 0, sum(limits, ())))
        yield rows
    for n in (63, 64, 65, 127, 128, 129, 191, 192):
        rows = []
        for i in range(n):
            flags, options = [(3, 0), (1, 8), (0, 4), (3, 4)][i % 4]
            if i in (0, n-1, 64):
                flags, options = 0, 0
            rows.append((flags, options, (-1, 1)*3))
        yield rows


CASES = list(fixtures())


class OverlapGuest(CameraRibbonOracle):
    def __init__(self, code, rows):
        mem = {}
        for addr, length in ((STACK-144, 160), (BASE, 52), (RECORDS, len(rows)*52), (BOXES, len(rows)*40)):
            mem.update(dict.fromkeys(range(addr, addr+length), 0x5a))
        super().__init__(code, mem, phase=0, entry=ENTRY, args=(RECORDS, len(rows)))
        self.rows = rows
        for i, (flags, options, _) in enumerate(rows):
            self.put(RECORDS+52*i+21, flags, 1)
            self.put(RECORDS+52*i+22, options, 1)
        self.events.clear()

    def record_call(self, target):
        self.params = tuple(self.arguments(WIDTH[target]))
        if target != SHIFT:
            self.calls.append((target, *self.params))

    def hook(self, target):
        args = self.params
        hi = lo = 0
        if target == ALLOC:
            hi = BOXES
        elif target == BOUNDS:
            i = (args[0]-RECORDS)//52
            for k, x in enumerate(self.rows[i][2]):
                self.put(args[1]+26+2*k, x & 65535, 2)
        elif target == CLEAR:
            for i in range(args[1]):
                self.put(args[0]+i, 0, 1)
        elif target == SHIFT:
            a, b, c, d = args
            assert c == 0 and d < 64
            value = ((a << 32 | b) << d) & MASK
            hi, lo = value >> 32, value & 0xffffffff
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xBAD00000+r
        self.r[2], self.r[3] = hi, lo

    def bits(self, addr):
        return [self.get(addr+i, 4) << 32 | self.get(addr+i+4, 4) for i in (0, 8, 16)]

    def result(self):
        values = self.bits(FIRST)+self.bits(SECOND)
        for i in range(len(self.rows)):
            values.extend(self.bits(BOXES+40*i))
            values.append(self.get(BOXES+40*i+24, 1))
        return values


def intersects(left, right):
    for axis in (0, 2, 4):
        a, b = left[axis:axis+2]
        c, d = right[axis:axis+2]
        if not (a <= c < b or c < a < d or a < d < b):
            return False
    return True


class ResourceOverlapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>289I', cls.rom, 0x44fd0))

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_15017B20'], ENTRY)
        start = elf_slot_offset(elf, ENTRY, 1156)
        self.assertEqual(elf[start:start+1156], self.rom[0x44fd0:0x45454])
        caller = elf_slot_offset(elf, 0x15017930, 496)
        self.assertEqual(elf[caller:caller+496], self.rom[0x44de0:0x44fd0])
        self.assertEqual(struct.unpack_from('>4I', self.rom, 0x44e24),
                         (0x00002812, 0xada50000, 0x0d405ec8, 0x8e040000))
        data, refs = payload(C/'build/src/game_44C40.c.o', 'func_15017B20')
        self.assertEqual(len(refs), 22)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_15017B20' for r in csv.DictReader(ledger)))

    def test_paths(self):
        seen = set()
        for rows in CASES:
            guest = OverlapGuest(self.code, rows).run()
            seen.update(guest.visits)
            calls = [(ALLOC, 40*len(rows), 1, 1, 0)]
            self.assertEqual(guest.get(BASE, 4), BOXES)
            groups = [[], []]
            for i, (flags, options, _) in enumerate(rows):
                calls.extend([(TRIG, RECORDS+52*i), (BOUNDS, RECORDS+52*i, BOXES+40*i)])
                if not options & 4:
                    groups[0 if flags & 3 == 3 or options & 8 else 1].append(i)
            calls.extend([(CLEAR, FIRST, 24), (CLEAR, SECOND, 24)])
            for addr, group in zip((FIRST, SECOND), groups):
                self.assertEqual(guest.bits(addr), [sum(1 << (j % 64) for j in group if j//64 == k)
                                                   for k in range(3)])
            for i, (_, _, limits) in enumerate(rows):
                addr = BOXES+40*i
                selected = []
                expected = [0x5a5a5a5a5a5a5a5a]*3
                if i in groups[1]:
                    calls.append((CLEAR, addr, 24))
                    selected = [j for j in groups[1] if intersects(limits, rows[j][2])]
                    expected = [sum(1 << (j % 64) for j in selected if j//64 == k) for k in range(3)]
                self.assertEqual(guest.bits(addr), expected)
                self.assertEqual(guest.get(addr+24, 1), len(selected))
            self.assertEqual(guest.calls, calls)
        # The outer loop requires s6 > 0. The inner blezl tests the same saved
        # count, so its delay slot is annulled on every reachable path.
        self.assertEqual((self.code[117], self.code[144]), (0x1ac0009f, 0x5ac00074))
        self.assertEqual({(pc-ENTRY)//4 for pc in seen}, set(range(289))-{145})

    def test_native(self):
        owner = (C/'src/game_44C40.c').read_text()
        record = owner[owner.index('typedef struct {\n    u8 pad0[0x15];'):owner.index('void func_15017B20(')]
        fragment = owner[owner.index('typedef struct {\n    u64 overlaps'):owner.index('#undef OVERLAP_44C40')]
        data = []
        for rows in CASES:
            guest = OverlapGuest(self.code, rows).run()
            inputs = ['{%d,%d,{%s}}' % (flags, opts, ','.join(map(str, limits))) for flags, opts, limits in rows]
            expected = ','.join(hex(v)+'ULL' for v in guest.result())
            data.append('{%d,{%s},{%s}}' % (len(rows), ','.join(inputs) or '{0,0,{0}}', expected))
        source = """
typedef unsigned char u8;
typedef unsigned int u32;
typedef int s32;
typedef signed short s16;
typedef unsigned long long u64;
void *allocate_memory(s32,s32,s32,s32);
s32 func_15017FA4();
void bzero(void *,int);
""" + record + fragment + """
typedef char CheckSizes[sizeof(ResourceRecord44C40)==52 && sizeof(ResourceBounds44C40)==40 ? 1 : -1];
ResourceBounds44C40 *D_800D309C;
u64 D_800D30A0[3], D_800D30B8[3];
static ResourceBounds44C40 boxes[192];
static ResourceRecord44C40 records[192];
static const struct Case {
    int n;
    struct Input { u8 flags,options; s16 limits[6]; } input[192];
    u64 expected[774];
} cases[] = {
""" + ',\n'.join(data) + """
};
static const struct Case *row;
static int next,phase,error,clears;
void *allocate_memory(s32 size,s32 a,s32 b,s32 c) {
    if(phase || size!=row->n*40 || a!=1 || b!=1 || c) error=1;
    phase=1;
    return boxes;
}
void func_150A0D14(ResourceRecord44C40 *p) {
    if(phase!=1 || p!=records+next || D_800D309C!=boxes) error=1;
    phase=2;
}
s32 func_15017FA4(ResourceRecord44C40 *p,ResourceBounds44C40 *box) {
    if(phase!=2 || p!=records+next || box!=boxes+next) error=1;
    const s16 *l=row->input[next++].limits;
    box->minX=l[0]; box->maxX=l[1];
    box->minY=l[2]; box->maxY=l[3];
    box->minZ=l[4]; box->maxZ=l[5];
    phase=1;
    return 0;
}
void bzero(void *p,int size) {
    if(phase!=1 || next!=row->n || size!=24) error=1;
    if(clears==0 && p!=D_800D30A0) error=1;
    if(clears==1 && p!=D_800D30B8) error=1;
    if(clears>=2) {
        int found=0;
        for(int i=0;i<row->n;i++) if(p==boxes[i].overlaps && row->expected[3+i/64]&(1ULL<<(i%64))) found++;
        if(found!=1) error=1;
    }
    clears++;
    for(int i=0;i<size;i++) ((u8 *)p)[i]=0;
}
static int run(void) {
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        phase=next=error=clears=0;
        D_800D309C=0;
        for(int j=0;j<3;j++) D_800D30A0[j]=D_800D30B8[j]=~0ULL;
        for(int i=0;i<row->n;i++) {
            records[i].flags=row->input[i].flags;
            records[i].options=row->input[i].options;
            for(int j=0;j<40;j++) ((u8 *)&boxes[i])[j]=0x5a;
        }
        func_15017B20(records,row->n);
        if(error || phase!=1 || next!=row->n || D_800D309C!=boxes) return 1;
        int wanted=2;
        for(int j=0;j<3;j++) if(D_800D30A0[j]!=row->expected[j] || D_800D30B8[j]!=row->expected[j+3]) return 1;
        for(int i=0;i<row->n;i++) {
            if(row->expected[3+i/64]&(1ULL<<(i%64))) wanted++;
            for(int j=0;j<3;j++) if(boxes[i].overlaps[j]!=row->expected[6+i*4+j]) return 1;
            if(boxes[i].count!=row->expected[9+i*4] || boxes[i].pad19!=0x5a) return 1;
        }
        if(clears!=wanted) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'overlap.c', Path(temp)/'overlap'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
