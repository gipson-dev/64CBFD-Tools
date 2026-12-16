"""Compare resource record selection against the US retail instructions."""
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
ENTRY, LOAD, PREPARE, ALLOC, CLEAR = 0x15017930, 0x1502B7F0, 0x15017B20, 0x10003C40, 0x100226F0
COUNT, BASE, LIST, USED = 0x800D3094, 0x800D3098, 0x800D3270, 0x800D3274
BIG, SMALL, RECORDS, OUTPUT = 0x800D30F0, 0x800D30D0, 0x110000, 0x120000
WIDTH = {LOAD: 5, PREPARE: 2, ALLOC: 4, CLEAR: 2}
TYPES = (2, 7, 1, 1, 1, 1, 0, 63, 1)
SUBTYPES = (2, 0, 3, 2, 0, 6, 0, 6, 2)
CASES = [(i, size, mode) for i in (-1, 0, 69) for size in (0, 51, 52, 156, 208, 468, 519)
         for mode in (0, 1, 2, 3)]


class RecordGuest(CameraRibbonOracle):
    def __init__(self, code, index, size, mode):
        mem = {}
        for addr, length in ((STACK-80, 112), (COUNT, 8), (SMALL, 424),
                             (RECORDS, 52*9), (OUTPUT, 36)):
            mem.update(dict.fromkeys(range(addr, addr+length), 0))
        super().__init__(code, mem, phase=0, entry=ENTRY, args=(index & 0xffffffff,))
        self.size, self.mode = size, mode
        self.put(LIST, 9, 4)
        self.put(USED, 17, 4)
        for i, kind in enumerate(TYPES):
            rec = RECORDS+52*i
            self.put(rec+21, 4*kind+(i & 3), 1)
            self.put(rec+23, SUBTYPES[i], 1)
            self.put(rec+32, 77+i, 4)
            self.put(OUTPUT+4*i, 555, 4)
        self.events.clear()

    def execute(self, word):
        if word == 0x0041001B:  # divu $v0, $at
            self.lo, self.hi = divmod(self.r[2] & 0xffffffff, self.r[1] & 0xffffffff)
        else:
            super().execute(word)

    def record_call(self, target):
        self.params = tuple(self.arguments(WIDTH[target]))
        self.calls.append((target, *self.params))

    def hook(self, target):
        result = 0
        if target == LOAD:
            self.put(self.params[0], RECORDS, 4)
            result = self.size
        elif target == PREPARE:
            assert self.get(COUNT, 4) == self.size//52
            if self.mode == 2:
                self.put(COUNT, 0, 4)
        elif target == ALLOC:
            if self.mode == 3:
                self.put(COUNT, 0, 4)
            if self.mode != 1:
                result = OUTPUT
        for r in (*range(1, 16), 24, 25):
            self.r[r] = 0xBAD00000+r
        self.r[2] = result

    def results(self):
        values = [v for call in self.calls for v in call]
        values.extend(self.get(addr, 4) for addr in (COUNT, LIST, USED))
        for i in range(9):
            values.extend((self.get(RECORDS+52*i+32, 4), self.get(OUTPUT+4*i, 4)))
        return values


class ResourceRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>124I', cls.rom, 0x44DE0))

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_15017930'], ENTRY)
        start = elf_slot_offset(elf, ENTRY, 496)
        self.assertEqual(elf[start:start+496], self.rom[0x44DE0:0x44FD0])
        self.assertEqual(struct.unpack_from('>4I', self.rom, 0x3522C),
                         (0x3C04800C, 0x0D405E4C, 0x8C84E9F0, 0x0D405940))
        self.assertEqual(struct.unpack_from('>3I', self.rom, 0x44FE0),
                         (0x00A0B025, 0x24170028, 0x0080F025))
        data, refs = payload(C/'build/src/game_44C40.c.o', 'func_15017930')
        self.assertEqual(len(refs), 25)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_15017930' for r in csv.DictReader(ledger)))

    def test_paths(self):
        seen = set()
        for case in CASES:
            index, size, mode = case
            guest = RecordGuest(self.code, *case).run()
            seen.update(guest.visits)
            n = 0 if mode == 2 else size//52
            selected = [j for j in (3, 4, 5, 8) if j < n]
            expected = [(LOAD, BASE, 3, 12, index & 0xffffffff, 5), (PREPARE, RECORDS, size//52)]
            if selected:
                expected.append((ALLOC, 4*len(selected), 1, 0, 0))
            self.assertEqual(guest.calls, expected+[(CLEAR, BIG, 384), (CLEAR, SMALL, 32)])
            self.assertEqual(guest.get(USED, 4), len(selected))
            self.assertEqual(guest.get(LIST, 4), OUTPUT if selected and mode != 1 else 0)
            for j in range(9):
                self.assertEqual(guest.get(RECORDS+j*52+32, 4), 0 if j < min(2, n) else 77+j)
                stored = mode == 0 and j < len(selected)
                self.assertEqual(guest.get(OUTPUT+4*j, 4), RECORDS+52*selected[j] if stored else 555)
        self.assertEqual({(pc-ENTRY)//4 for pc in seen}, set(range(124)))

    def test_native(self):
        owner = (C/'src/game_44C40.c').read_text()
        start = owner.index('typedef struct {\n    s16 x, y, z;')
        fragment = owner[start:owner.index('\n}', owner.index('void func_15017930(s32 index) {'))+2]
        rows = []
        for case in CASES:
            values = RecordGuest(self.code, *case).run().results()
            rows.append('{%d,%d,%d,%d,{%s}}' % (*case, len(values), ','.join(map(str, values))))
        source = """
typedef unsigned char u8;
typedef unsigned int u32;
typedef int s32;
typedef signed short s16;
typedef float f32;
static const struct Case { int index,size,mode,n; u32 expected[48]; } cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed;
static void check(u32 value) {
    if(pos>=row->n || row->expected[pos++]!=value) failed=1;
}
s32 D_800D3094;
u32 func_1502B7F0(void **, u32, ...);
void bzero(void *,int);
""" + fragment + """
ResourceRecord44C40 *D_800D3098, **D_800D3270;
s32 D_800D3274;
u8 D_800D30F0[384], D_800D30D0[32];
static ResourceRecord44C40 records[9] __attribute__((section(".records")));
static ResourceRecord44C40 *output[9] __attribute__((section(".output")));
u32 func_1502B7F0(void **slot,u32 depth,...) {
    __builtin_va_list ap;
    __builtin_va_start(ap, depth);
    check(0x1502B7F0); check(slot==(void **)&D_800D3098 ? 0x800D3098 : 0);
    check(depth);
    for(int i=0;i<3;i++) check(__builtin_va_arg(ap,int));
    __builtin_va_end(ap);
    D_800D3098=records;
    return row->size;
}
void func_15017B20(ResourceRecord44C40 *p,s32 n) {
    check(0x15017B20); check((u32)p); check(n);
    if(D_800D3094!=n) failed=1;
    if(row->mode==2) D_800D3094=0;
}
void *allocate_memory(s32 n,s32 a,s32 b,s32 c) {
    check(0x10003C40); check(n); check(a); check(b); check(c);
    if(row->mode==3) D_800D3094=0;
    return row->mode==1 ? 0 : output;
}
void bzero(void *p,int size) {
    check(0x100226F0);
    check(p==D_800D30F0 ? 0x800D30F0 : p==D_800D30D0 ? 0x800D30D0 : 0);
    check(size);
}
static int run(void) {
    const u8 types[]={2,7,1,1,1,1,0,63,1}, subtypes[]={2,0,3,2,0,6,0,6,2};
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        pos=failed=0;
        D_800D3270=(void *)9;
        D_800D3274=17;
        D_800D3098=0;
        for(int i=0;i<9;i++) {
            records[i].flags=4*types[i]+(i&3);
            records[i].subtype=subtypes[i];
            records[i].field20=77+i;
            output[i]=(void *)555;
        }
        func_15017930(row->index);
        check(D_800D3094); check((u32)D_800D3270); check(D_800D3274);
        for(int i=0;i<9;i++) {
            check(records[i].field20);
            check((u32)output[i]);
        }
        if(failed || pos!=row->n) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'records.c', Path(temp)/'records'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-Wno-sign-compare',
                                       '-Wl,--section-start=.records=0x110000,--section-start=.output=0x120000',
                                       str(src), '-o', str(exe)], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
