"""Exercise the resource pair loader against the original US code."""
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
ENTRY, PAIRS, HEADER = 0x150031EC, 0x110000, 0x120000
LOAD, RESET, ALLOC, CLEAR = 0x1502B6BC, 0x150034B4, 0x10003C40, 0x100226F0
INSTALL, FIRST, PATCH, RETAIN, EXTRA = 0x15003120, 0x150039BC, 0x150049A4, 0x1510CE60, 0x1510D0EC
WIDTH = {LOAD: 6, RESET: 0, ALLOC: 4, CLEAR: 2, INSTALL: 3, FIRST: 1, PATCH: 3, RETAIN: 5, EXTRA: 4}
TABLE, SCENE, IDS = 0x800B0E00, 0x130000, 0x140000
CASES = [(index, count, mode) for index in (0, 68, 69, 79)
         for count in (-1, 0, 1, 5) for mode in (0, 1, 2)]


class PairGuest(CameraRibbonOracle):
    def __init__(self, code, index, count, mode):
        mem = {}
        for addr, length in ((STACK-112, 144), (PAIRS, 40), (HEADER, 1280), (TABLE-16, 100),
                             (SCENE, 80), (IDS, 64), (0x80082B20, 16)):
            mem.update(dict.fromkeys(range(addr, addr+length), 0))
        super().__init__(code, mem, phase=0, entry=ENTRY, args=(index,))
        self.count, self.mode, self.allocations = count, mode, 0
        self.put(TABLE-16, SCENE, 4)
        self.put(SCENE+75, mode, 1)
        for j in range(3):
            self.put(0x80082B20+4*j, IDS+16*j, 4)
            self.put(IDS+16*j, 11*j if j == 1 else 0, 4)
            self.put(IDS+16*j+4, 20+j, 4)
        for i in range(5):
            h = HEADER+256*i
            self.put(PAIRS+8*i, 0 if mode == 2 and i == 1 else h, 4)
            self.put(PAIRS+8*i+4, 0 if mode == 2 and i == 2 else 256, 4)
            for off, v in ((0, 104), (8, 0 if i == 3 else 120), (16, 144), (32, 160)):
                self.put(h+off, v, 4)
        for offset in (0, 16, 32, 64):
            for i in range(4):
                self.put(TABLE+offset+4*i, 777, 4)
        self.events.clear()

    def record_call(self, target):
        args = list(self.arguments(WIDTH[target]))
        self.params = args
        if target == LOAD:
            args = [args[1], *args[3:]]
        elif target == EXTRA:
            args = [args[0], *args[2:]]
        self.calls.append((target, *args))

    def hook(self, target):
        v = 0
        if target == LOAD:
            self.put(self.params[0], int(self.count >= 0), 4)
            self.put(self.params[2], max(self.count, 0), 4)
            v = PAIRS
        elif target == ALLOC:
            v = 0x150000 + self.allocations*256
            self.allocations += 1
        elif target == FIRST and self.mode == 1:
            self.put(TABLE, HEADER+108, 4)
        elif target == EXTRA:
            self.put(SCENE+75, 2, 1)
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xBAD00000+r
        self.r[2] = v

    def results(self):
        out = [v for call in self.calls for v in call]
        out.extend(self.get(TABLE+off+4*i, 4) for off in (0, 16, 32, 64) for i in range(4))
        out.extend(self.get(HEADER+256*i+off, 4) for i in range(5) for off in (0, 8, 16))
        out.extend([self.get(TABLE+56, 1), self.get(TABLE+80, 4)])
        return out


class ResourcePairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from('>178I', cls.rom, 0x3069C))
        source = (C/'src/game_305D0.c').read_text()
        start = source.index('typedef struct {\n    u32 *header;')
        cls.fragment = source[start:source.index('\n}', source.index('void func_150031EC(s32 index) {'))+2]

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms['func_150031EC'], ENTRY)
        start = elf_slot_offset(self.elf, ENTRY, 712)
        self.assertEqual(self.elf[start:start+712], self.rom[0x3069C:0x30964])
        self.assertEqual(struct.unpack_from('>4I', self.rom, 0x352C0),
                         (0x3C04800C, 0x0D400C7B, 0x8C84E9F0, 0x3C04800C))
        data, refs = payload(C/'build/src/game_305D0.c.o', 'func_150031EC')
        self.assertEqual(len(refs), 40)
        self.assertEqual(bound_blob(data, refs, syms, elf_order=True), self.code)
        self.assertEqual([a for a, rs in refs.items() if rs[0][1] == 'D_800B0E44'], [96, 100, 84, 112])
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_150031EC' for r in csv.DictReader(ledger)))

    def test_paths(self):
        seen = set()
        for case in CASES:
            index, count, mode = case
            guest = PairGuest(self.code, *case).run()
            seen.update(guest.visits)
            self.assertEqual(guest.calls[0], (LOAD, 0, 2, 4, index if index < 69 else 0))
            self.assertEqual([c[2] for c in guest.calls if c[0] == CLEAR],
                             [count, count] if count >= 0 else [])
            self.assertEqual([c[1] for c in guest.calls if c[0] == EXTRA],
                             [11, 22] if mode == 1 else [])
        self.assertEqual({(pc-ENTRY)//4 for pc in seen}, set(range(178)))

    def test_native(self):
        rows = []
        for case in CASES:
            values = PairGuest(self.code, *case).run().results()
            rows.append('{%d,%d,%d,%d,{%s}}' % (*case, len(values), ','.join(map(str, values))))
        source = """
typedef unsigned char u8;
typedef signed char s8;
typedef unsigned int u32;
typedef int s32;
static const struct Case { int index,count,mode,n; u32 expected[160]; } cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed, allocations;
static void check(u32 value) {
    if(pos>=row->n || row->expected[pos++]!=value) failed=1;
}
static s32 D_800B0E00[4];
static u32 **D_800B0E30;
static u8 *D_800B0E34;
void *allocate_memory(s32 n,s32 a,s32 b,s32 c) {
    check(0x10003C40); check(n); check(a); check(b); check(c);
    return (void *)(0x150000+256*allocations++);
}
void bzero(void *p,int size) { check(0x100226F0); check((u32)p); check(size); }
void func_15003120(s32 i,u32 base,u32 *records) {
    check(0x15003120); check(i); check(base); check((u32)records);
}
""" + self.fragment + """
s32 D_800B0E04[3];
u32 D_800B0E10[4], D_800B0E14[3], D_800B0E20[4], D_800B0E40[4], D_800B0E44[3];
u8 D_800B0E38, *D_800B0DF0;
ResourcePair *D_800B0E50;
s32 *D_80082B20[3];
static ResourcePair pairs[5] __attribute__((section(".pairs")));
static u32 headers[5][64] __attribute__((section(".headers")));
static s32 ids[3][4]={{0,20},{11,21},{0,22}};
static u8 scene[80];
void *func_1502B6BC(s32 *size, s32 n, s32 *count, s32 depth, ...) {
    __builtin_va_list ap;
    __builtin_va_start(ap, depth);
    check(0x1502B6BC); check(n); check(depth);
    check(__builtin_va_arg(ap,s32)); check(__builtin_va_arg(ap,s32));
    __builtin_va_end(ap);
    *size=row->count>=0; *count=*size?row->count:0;
    return pairs;
}
s32 func_150034B4(void) {
    check(0x150034B4);
    /* Mirror the three interior labels at the original call boundary. */
    for(int i=0;i<3;i++) {
        D_800B0E00[i+1]=D_800B0E04[i];
        D_800B0E10[i+1]=D_800B0E14[i];
        D_800B0E40[i+1]=D_800B0E44[i];
    }
    return 0;
}
void func_150039BC(s32 p) {
    check(0x150039BC); check(p);
    if(row->mode==1) D_800B0E00[0]=0x12006C;
}
void func_150049A4(s8 *p,u32 offset,u32 base) {
    check(0x150049A4); check((u32)p); check(offset); check(base);
}
s32 func_1510CE60(void *p,s32 a,s32 b,s32 c,s32 *out) {
    check(0x1510CE60); check((u32)p); check(a); check(b); check(c); check((u32)out);
    return 0;
}
u32 func_1510D0EC(s32 id,s32 *size,s32 priority,s32 keep) {
    check(0x1510D0EC); check(id); check(priority); check(keep);
    *size=1; scene[75]=2;
    return 0;
}
static int run(void) {
    D_800B0DF0=scene;
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        pos=failed=allocations=0;
        scene[75]=row->mode;
        D_800B0E38=0;
        D_800B0E50=0;
        for(int i=0;i<3;i++) {
            D_80082B20[i]=ids[i];
            D_800B0E04[i]=D_800B0E14[i]=D_800B0E44[i]=777;
        }
        for(int i=0;i<4;i++) D_800B0E00[i]=D_800B0E10[i]=D_800B0E20[i]=D_800B0E40[i]=777;
        for(int i=0;i<5;i++) {
            pairs[i].header=(row->mode==2 && i==1)?0:headers[i];
            pairs[i].size=(row->mode==2 && i==2)?0:256;
            headers[i][0]=104; headers[i][2]=i==3?0:120;
            headers[i][4]=144; headers[i][8]=160;
        }
        func_150031EC(row->index);
        for(int i=0;i<4;i++) check(D_800B0E00[i]);
        for(int i=0;i<4;i++) check(D_800B0E10[i]);
        for(int i=0;i<4;i++) check(D_800B0E20[i]);
        for(int i=0;i<4;i++) check(D_800B0E40[i]);
        for(int i=0;i<5;i++) {
            check(headers[i][0]); check(headers[i][2]); check(headers[i][4]);
        }
        check(D_800B0E38); check((u32)D_800B0E50);
        if(failed || pos!=row->n) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'pairs.c', Path(temp)/'pairs'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', '-Wno-sign-compare',
                                   '-Wl,--section-start=.pairs=0x110000,--section-start=.headers=0x120000',
                                   str(src), '-o', str(exe)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                             'native resource pair fixture failed')
