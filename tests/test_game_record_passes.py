"""Exercise the three resource passes against the original US code."""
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
ENTRY, RECORDS, OTHER = 0x15003668, 0x110000, 0x120000
RESET, BEGIN, COLLECT, COMMIT, PROCESS, END = (
    0x15001970, 0x150026C4, 0x15002724, 0x15002754, 0x15001460, 0x150026E8,
)
CONTEXT, SIZE = 0x1510F800, 0x15002878
COUNT, TABLE, CURSOR = 0x800DBEF0, 0x800DBEF4, 0x800DBE38
FIXED, BASE, HEIGHT, MODE = 0x800B0E00, 0x8003809C, 0x800D3300, 0x800D2C68
FLAGS = (0, 0xA0, 0x40, 0xE0)
CASES = [(n, change, size) for n in (-1, 0, 1, 4) for change in range(4)
         for size in (0, 9, 16, 0xFFFFFFFE)]


class ResourceGuest(CameraRibbonOracle):
    def __init__(self, words, count, change, size, phase):
        memory = {}
        for addr, length in ((STACK-56, 88), (RECORDS, 640), (OTHER, 640),
                             (COUNT, 8), (CURSOR, 8), (FIXED, 16), (BASE, 4), (HEIGHT, 8),
                             (MODE, 1), (0x800D3668, 8), (0x800DBE62, 1), (0x800D2C2C, 4)):
            memory.update(dict.fromkeys(range(addr, addr+length), 0xAD))
        super().__init__(words, memory, phase=phase, entry=ENTRY, args=(0xFEED,))
        self.change, self.size = change, size
        for addr, value in ((COUNT, count), (TABLE, RECORDS), (CURSOR, 0x1FFFE),
                            (FIXED, 10), (FIXED+12, 11), (BASE, 0x1234), (CURSOR+4, 0xFEDCBA98)):
            self.put(addr, value & 0xFFFFFFFF, 4)
        for base, offset in ((RECORDS, 20), (OTHER, 30)):
            for i, flag in enumerate(FLAGS):
                self.put(base+160*i+28, offset+i, 4)
                self.put(base+160*i+79, flag, 1)
        self.events.clear()

    def record_call(self, target):
        arg = 0 if target in (RESET, COMMIT, SIZE) else self.r[4]
        self.calls.append((target, arg))

    def hook(self, target):
        arg = self.calls[-1][1]
        if target == COLLECT and arg in (10, 11):
            self.put(FIXED+(arg-10)*12, arg+100, 4)
        if target == COLLECT and arg == 20 and self.change == 1:
            self.put(COUNT, 3, 4)
            self.put(TABLE, OTHER, 4)
        if target == PROCESS and arg < 100:
            self.put(CURSOR, (self.get(CURSOR, 4)+arg+0x10000) & 0xFFFFFFFF, 4)
            if self.change == 2 and arg == 20:
                self.put(TABLE, OTHER, 4)
            if self.change == 3:
                self.put(COUNT, 0, 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAD00000+i
        self.r[2] = self.size if target == SIZE else 0xDEAD


class RecordPassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from('>142I', cls.rom, 0x30B18))
        cls.syms = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        source = (C/'src/game_305D0.c').read_text()
        start = source.index('void func_15001460(s32);')
        cls.fragment = source[start:source.index('\n}', start)+2]
        data, refs = payload(C/'build/src/game_305D0.c.o', 'func_15003668')
        assert len(refs) == 49 and bound_blob(data, refs, cls.syms) == cls.code
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15003668']
        assert len(rows) == 20
        raw = bytearray(data)
        for row in rows:
            i = int(row['offset'], 0)
            assert struct.unpack_from('>I', raw, i)[0] == int(row['replacement'], 0)
            assert row['expected_relocations'] == row['replacement_relocations']
            struct.pack_into('>I', raw, i, int(row['expected'], 0))
        cls.raw = bound_blob(bytes(raw), refs, cls.syms)
        assert sum(a == b for a, b in zip(cls.raw, cls.code)) == 122

    def test_linked(self):
        self.assertEqual(self.syms['func_15003668'], ENTRY)
        start = elf_slot_offset(self.elf, ENTRY, 568)
        self.assertEqual(self.elf[start:start+568], self.rom[0x30B18:0x30D50])
        # The original caller passes the level value and discards the result.
        self.assertEqual(struct.unpack_from('>4I', self.rom, 0x352EC),
                         (0x3C04800C, 0x0D400D9A, 0x8C84E9F0, 0x0D400E28))

    def test_paths(self):
        seen = set()
        for case in CASES:
            raw, retail = [ResourceGuest(w, *case, phase).run()
                           for w, phase in ((self.raw, 0), (self.code, 8))]
            seen.update(retail.visits)
            self.assertEqual(raw.calls, retail.calls)
            self.assertEqual(*([e for e in m.events if e[1] >= RECORDS] for m in (raw, retail)))
            self.assertEqual(retail.calls[-4:], [(END, 2), (CONTEXT, 0), (SIZE, 0), (CONTEXT, 2)])
            self.assertEqual(retail.get(HEIGHT+4, 4), 0xDCBA9800)
            self.assertEqual(retail.get(0x800D366C, 4), (0x1234+((case[2]+7) & ~7)) & 0xFFFFFFFF)
        # The likely branch clears unk58 in its delay slot and skips the duplicate store.
        self.assertEqual(set(range(142))-{(pc-ENTRY)//4 for pc in seen}, {94})

    def test_native(self):
        rows = []
        for case in CASES:
            model = ResourceGuest(self.code, *case, 0).run()
            calls = [v for pair in model.calls for v in pair]
            fields = [model.get(base+160*i+off, 2) for base in (RECORDS, OTHER)
                      for i in range(4) for off in (86, 88)]
            rows.append('{%d,%d,%du,%d,{%s},{%s}}' % (*case, len(calls),
                        ','.join(map(str, calls)), ','.join(map(str, fields))))
        source = """
#include <ultra64.h>
#include "structs.h"
static struct131 records[8];
static struct131 *D_800DBEF4;
static s32 D_800DBEF0, D_800DBE38, D_800DBE3C, D_800D2C2C, D_800D3300[2];
static s32 D_800D3668, D_800D366C, D_800B0E00[4];
static u32 D_8003809C;
static u8 D_800DBE62, D_800D2C68;
static const struct Case { int count, change; u32 size; int n; u32 calls[64], fields[16]; } cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int index, failed;
static void check(u32 target, u32 arg) {
    if(index>=row->n || row->calls[index]!=target || row->calls[index+1]!=arg) failed=1;
    index+=2;
}
void func_15001970(void) { check(0x15001970,0); if(D_800DBE62) failed=2; }
void func_150026C4(s32 i) { check(0x150026C4,i); if(D_800D2C68) failed=3; }
void func_150026E8(s32 i) { check(0x150026E8,i); if(D_800D2C68!=(i==2)) failed=4; }
void func_15002724(s32 i) {
    check(0x15002724,i);
    if(i==10 || i==11) D_800B0E00[(i-10)*3]=i+100;
    if(i==20 && row->change==1) { D_800DBEF0=3; D_800DBEF4=records+4; }
}
""" + self.fragment + """
void func_15001460(s32 i) {
    check(0x15001460,i);
    if(i<100) {
        if(D_800D2C68!=1 || D_800D2C2C) failed=5;
        D_800DBE38+=i+0x10000;
        if(row->change==2 && i==20) D_800DBEF4=records+4;
        if(row->change==3) D_800DBEF0=0;
    }
}
void func_15002754(void) { check(0x15002754,0); }
s32 func_15002878(void) { check(0x15002878,0); return row->size; }
void func_1510F800(s32 i) {
    check(0x1510F800,i);
    if(D_800D2C68 || D_800D3300[0] || (u32)D_800D3300[1]!=0xDCBA9800) failed=6;
}
static int run(void) {
    static const u8 flags[]={0,0xA0,0x40,0xE0};
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        index=failed=0;
        D_800DBEF0=row->count;
        D_800DBEF4=records;
        D_800DBE38=0x1FFFE; D_800DBE3C=0xFEDCBA98;
        D_800DBE62=D_800D2C68=D_800D3300[0]=D_800D2C2C=1;
        D_8003809C=0x1234; D_800B0E00[0]=10; D_800B0E00[3]=11;
        for(int i=0;i<8;i++) {
            records[i].unk1C=(i<4?20:30)+(i&3);
            records[i].unk4F=flags[i&3];
            records[i].unk56=records[i].unk58=0xADAD;
        }
        func_15003668(17);
        if(failed || index!=row->n || D_800D2C2C || D_800D3668!=0x1234 ||
           (u32)D_800D366C!=0x1234+((row->size+7)&~7u)) return 1;
        for(int i=0;i<8;i++) {
            if((u16)records[i].unk56!=row->fields[2*i] ||
               (u16)records[i].unk58!=row->fields[2*i+1]) return 2;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'records.c', Path(temp)/'records'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', '-Wno-unused-variable', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                             'native record passes fixture failed')
