"""Compare script dispatch in compiled C with the retail MIPS instructions."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_look_at_match import MatrixGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN, ENTRY = 'func_1509BBA0', 0x1509BBA0
LIST, NODE, MAP = 0x800D2F48, 0x200000, 0x300000
CONTEXT, KEY, STATE = 0x8003C8E0, 0x800D2E48, 0x800D2E70
PENDING, DIRTY = 0x800D2F58, 0x800D3858


class ScriptGuest(MatrixGuest):
    """Model integer instructions and allow helpers to change the live list."""

    def execute(self, w):
        rs, rt, rd = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31
        if w >> 26 == 0 and w & 63 in (3, 4, 36, 42):
            a, b = self.r[rs], self.r[rt]
            self.r[rd] = {3: signed(b) >> (w >> 6 & 31), 4: b << (a & 31),
                          36: a & b, 42: int(signed(a) < signed(b))}[w & 63] & 0xFFFFFFFF
        else:
            super().execute(w)

    def call(self, address):
        assert self.r[29] == self.STACK - 56
        result = 0xAA55
        if address == 0x15096D08:
            self.events.append(1)
            self.put(LIST+4, 0, 4)
        elif address == 0x1509BE40:
            assert self.r[4:7] == [0, 0x2000, 0x93]
            self.events.append(2)
            result = int(self.route != 0)
        elif address == 0x1509C228:
            self.events.append(3)
            self.put(LIST, self.count, 2)
        elif address == 0x150ADAF0:
            node, mode = self.r[4:6]
            context = self.get(CONTEXT, 4)
            assert context in (0x6000002, 0x6000003, 0x6000004)
            assert node in (NODE, NODE+32, NODE+64)
            assert self.get(KEY, 4) == self.get(node, 2) & 1023
            self.events.append(1000*(context & 255) + 10*(node-NODE)//32 + mode)
            if node == NODE:
                if self.change == 1:
                    self.put(node, self.get(node, 2) | 0x8000, 2)
                elif self.change == 2:
                    self.put(node+24, NODE+64, 4)
                elif self.change == 3:
                    self.put(LIST, 1, 2)
                elif self.change == 4:
                    self.put(LIST, 2, 2)
        else:
            assert address == 0x1509B4A0 and self.r[4:6] == [50 if self.route == 3 else 0xFFFF8001, 0]
            assert self.get(PENDING, 4) == 0
            self.events.append(4)
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xDEAD0000 + reg
        self.r[2] = result

    def run_case(self, words, mode, flags, active, route, change, count, pending):
        self.r[4] = mode
        self.route, self.change, self.count = route, change, count
        self.put(LIST, 0, 2)
        self.put(LIST+4, NODE, 4)
        self.put(0x800BE616, int(route == 2), 1)
        level = 50 if route == 3 else 0x8001
        self.put(0x800BE9F0, level, 4)
        self.put(0x800D2E4C, MAP, 4)
        self.put(PENDING, pending, 4)
        self.put(CONTEXT, 0, 4)
        self.put(KEY, 999, 4)
        self.put(DIRTY, 33, 4)
        for i, key in enumerate((7, 8, 23)):
            node = NODE+32*i
            self.put(node, key | (flags if i == 0 else 0), 2)
            self.put(node+2, 0x8001, 2)
            self.put(node+24, NODE+32 if i == 0 else 0, 4)
            self.put(STATE+key, 77, 1)
            self.put(MAP+(key >> 3), 128 if active and i == 0 else 0, 1)
        pc = 0
        for _ in range(500):
            self.visits.add(pc)
            w = words[pc]
            op = w >> 26
            if op in (4, 5, 6, 20, 21):
                a, b = self.r[w >> 21 & 31], self.r[w >> 16 & 31]
                take = signed(a) <= 0 if op == 6 else (a == b) == (op in (4, 20))
                if take or op < 20:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(words[pc+1])
                if op != 3:
                    break
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('script loop did not terminate')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        assert self.get(CONTEXT, 4) == 0 and len(self.events) <= 8
        allowed = {(PENDING, 4), (CONTEXT, 4), (DIRTY, 4), (KEY, 4)}
        allowed.update((NODE+32*i, 2) for i in range(3))
        allowed.update((STATE+k, 1) for k in (7, 8, 23))
        assert all((a, n) in allowed or self.STACK-56 <= a <= self.STACK-n for a, n in self.writes)
        return [self.get(x, 4) for x in (KEY, DIRTY, PENDING)] + [
            self.get(NODE, 2), *(self.get(STATE+k, 1) for k in (7, 8, 23)),
            *self.events, *([0]*(8-len(self.events)))]


class ScriptModeDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (C/'src/game_C8950.c').read_text()
        cls.fragment = '#include <ultra64.h>\n#include <stdarg.h>\n'
        cls.fragment += src[src.index('typedef struct ScriptNodeC8950'):src.index('#define SCRIPT_LIST')]
        cls.fragment += """
extern ScriptListC8950 D_800D2F48;
extern u8 D_800BE616;
extern s32 D_800BE9F0, D_800D3858, D_8003C8E0;
extern u8 *D_800D2E4C;
extern u8 D_800D2E70[256];
void func_1509C228(void);
s32 func_150ADAF0(void *, s32);
void func_1509B4A0(s32, s32);
s32 func_1509BE40(s32, ...);
"""
        begin = src.index('extern s32 D_800D2E48;')
        cls.fragment += src[begin:src.index('\n}', src.index('void func_1509BBA0(', begin))+2] + '\n'
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>168I', cls.rom, 0xC9050)
        cls.visits = set()
        cls.rows = []
        for mode, bits, active, route in itertools.product((1, 2, 4, 9), range(16), range(2), range(4)):
            flags = (bits & 1)*0x400 | (bits >> 1)*0x2000
            for change, count in ((0, 0), (0, 2), (1, 2), (2, 2), (3, 2), (4, 1)):
                case = [mode, flags, active, route, change, count, (bits ^ route) & 1]
                vm = ScriptGuest([0., 0., 0.])
                cls.rows.append(case + vm.run_case(cls.gold, *case))
                cls.visits.update(vm.visits)

    def test_slot_and_callers(self):
        data, refs = payload(C/'build/src/game_C8950.c.o', FN)
        self.assertEqual(len(refs), 37)
        self.assertEqual(tuple(bound_blob(data, refs)), self.gold)
        elf = (C/'build/conker.us.elf').read_bytes()
        for address, size in [(ENTRY, 672), (0x15019130, 740)]:
            pos = elf_slot_offset(elf, address, size)
            rom = address-0x15000000+0x2D4B0
            self.assertEqual(elf[pos:pos+size], self.rom[rom:rom+size])
        for site, mode in [(0x15008064, 4), (0x1500806C, 1), (0x1501914C, 2)]:
            self.assertEqual(struct.unpack_from('>II', self.rom, site-0x15000000+0x2D4B0),
                             (0x0D426EE8, 0x24040000 | mode))

    def test_guest_paths(self):
        self.assertEqual(len(self.rows), 3072)
        self.assertEqual(self.visits, set(range(168)))

    def test_native_dispatch(self):
        rows = ',\n'.join('{' + ','.join(map(str, row)) + '}' for row in self.rows)
        fixture = self.fragment + """
ScriptListC8950 D_800D2F48;
ScriptNodeC8950 nodes[3];
s32 D_800BE9F0, D_800D3858, D_8003C8E0, D_800D2E48, D_800D2F58;
s16 D_800BE9F2;
u8 D_800BE616, D_800D2E70[256], bitmap[32], *D_800D2E4C = bitmap;
static const int cases[][22] = {ROWS};
static int pos, error, change, count, route, events[8];
static void log_call(int value) {
    if (pos >= 8) error = 1;
    else events[pos++] = value;
}

void func_15096D08(void) {
    log_call(1);
    D_800D2F48.unk4 = 0;
}

s32 func_1509BE40(s32 n, ...) {
    va_list ap;
    va_start(ap, n);
    if (n || va_arg(ap, int) != 0x2000 || va_arg(ap, int) != 0x93) error = 2;
    va_end(ap);
    log_call(2);
    return route != 0;
}

void func_1509C228(void) {
    log_call(3);
    D_800D2F48.length = count;
}

s32 func_150ADAF0(void *ptr, s32 mode) {
    ScriptNodeC8950 *node = ptr;
    if (D_800D2E48 != (node->kind & 1023)) error = 3;
    log_call((D_8003C8E0 - 0x06000000)*1000 + 10*(node-nodes) + mode);
    if (node == nodes) {
        if (change == 1) node->kind |= 0x8000;
        if (change == 2) node->next = nodes+2;
        if (change == 3) D_800D2F48.length = 1;
        if (change == 4) D_800D2F48.length = 2;
    }
    return 0xAA55;
}

void func_1509B4A0(s32 value, s32 zero) {
    if (value != (route == 3 ? 50 : -32767) || zero || D_800D2F58) error = 4;
    log_call(4);
}

int run(void) {
    for (unsigned i = 0; i < sizeof(cases)/sizeof(cases[0]); i++) {
        const int *r = cases[i];
        pos = 0;
        for (int j = 0; j < 8; j++) events[j] = 0;
        route = r[3];
        change = r[4];
        count = r[5];
        D_800D2F58 = r[6];
        D_800D3858 = 33;
        D_800D2E48 = 999;
        D_800BE616 = route == 2;
        D_800BE9F0 = route == 3 ? 50 : 0x8001;
        D_800BE9F2 = (s16)D_800BE9F0;
        D_800D2F48.length = 0;
        D_800D2F48.unk4 = nodes;
        nodes[0].next = nodes + 1;
        nodes[0].kind = 7 | r[1];
        nodes[1].kind = 8;
        nodes[2].kind = 23;
        for (int j = 0; j < 3; j++) nodes[j].stamp = 0x8001;
        bitmap[0] = r[2] ? 128 : 0;
        D_800D2E70[7] = D_800D2E70[8] = D_800D2E70[23] = 77;
        func_1509BBA0(r[0]);
        if (error) return error;
        if (D_8003C8E0 || D_800D2E48 != r[7] || D_800D3858 != r[8] || D_800D2F58 != r[9]) return 5;
        if (nodes[0].kind != r[10] || D_800D2E70[7] != r[11] ||
            D_800D2E70[8] != r[12] || D_800D2E70[23] != r[13]) return 6;
        for (int j = 0; j < 8; j++) if (events[j] != r[14+j]) return 7;
    }
    return 0;
}
"""
        src = self.path/'native.c'
        src.write_text(fixture.replace('ROWS', rows) + START)
        binary = self.path/'native'
        proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(binary)],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
        result = subprocess.run([str(binary)], timeout=10)
        self.assertEqual(result.returncode, 0, 'native dispatch fixture failed')
