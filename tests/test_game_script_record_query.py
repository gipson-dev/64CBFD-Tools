"""Script record query through the retail VM type table and the 17-way switch."""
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
ENTRY, VM, ARGS, REC = 0x1509ed74, 0x150ae118, 0x110000, 0x120000
TABLE, SWITCH, ACTORS = 0x80088498, 0x8009f43c, 0x800cc2d0
LOOKUP, INDEX, MARK, FIRST = 0x151149ac, 0x15084000, 0x15114050, 0x151140c4
OFFSETS = (23, 28, 39, 62, 71, 79, 81, 89, 91, 95, 99, 101, 103, 105, 110, 125, 149)
CASES = [(cmd, seed) for cmd in (*range(18, 37), -1, 0x7fffffff, -0x80000000)
         for seed in range(16)]
MASK = 0xffffffff


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


def fixture(cmd, seed):
    key = 0x81233500 | (seed if seed != 15 else 255)
    arg = (-1, 0, 1, 2, 3)[seed % 5] if cmd in (33, 34) else 0x4234fa21
    flags = seed * 17
    marked = (-1, 0, 8, 24)[seed % 4]
    first = (-1, 0, 7, 31)[seed % 4]
    values = (-34.875, 0.75, -34.875 if seed & 1 else 123.75)
    return key, arg, flags, marked, first, values


def reference(cmd, seed):
    key, arg, flags, marked, first, values = fixture(cmd, seed)
    trace = [(ENTRY, key & ~0xf000, cmd & MASK, ARGS), (LOOKUP, key & 255)]
    if not seed:
        return 0, trace
    if cmd in (19, 20):
        if cmd == 20:
            trace.append((INDEX, arg & ~0xf000))
        index = -1 if cmd == 19 or seed & 1 else 8
        trace.append((MARK, REC, index & MASK))
        return int(index == marked), trace
    if cmd == 21:
        for i in (0, 8, 24) if seed < 12 else ():
            trace.append((MARK, REC, i))
            if i == marked:
                return 1, trace
        return 0, trace
    if cmd == 23:
        trace.append((FIRST, REC))
        return (0 if first < 0 else 8192 + first), trace
    if cmd in (33, 34) and arg in range(3):
        return (bits(values[arg]) if cmd == 33 else int(values[arg]) & MASK), trace
    result = {22: bool(flags & 4), 24: flags, 25: values[2] == values[0],
              26: 0x89abcdef, 27: seed & 3, 28: seed % 2 == 0,
              29: -32768, 30: 32767, 31: -17, 32: -12, 35: bool(seed & 4)}
    return result.get(cmd, 0) & MASK, trace


class QueryGuest(CameraRibbonOracle):
    def __init__(self, code, window, case, frame=56):
        cmd, self.seed = case
        key, arg, flags, self.marked, self.first, values = fixture(*case)
        self.frame = frame
        memory = dict.fromkeys(range(STACK-128, STACK+32), 0x5a)
        memory.update(dict.fromkeys(range(REC, REC+160), 0))
        for base, size in ((ARGS, 12), (TABLE+8, 4), (SWITCH, 68)):
            memory.update(dict.fromkeys(range(base, base+size), 0))
        for i in range(25):
            memory.update(dict.fromkeys(range(ACTORS+i*812, ACTORS+i*812+4), 0))
        connected = {VM+4*i: w for i, w in enumerate(window)}
        connected.update({ENTRY+4*i: w for i, w in enumerate(code)})
        super().__init__(window, memory, entry=VM, args=(ARGS,), connected=connected)
        self.r[23] = self.before[23] = self.r[31]
        for i, x in enumerate((key, cmd, arg)):
            self.put(ARGS+4*i, x & MASK, 4)
        self.put(TABLE+8, ENTRY, 4)
        for i, off in enumerate(OFFSETS):
            self.put(SWITCH+4*i, ENTRY+4*off, 4)
        for i in range(25):
            self.put(ACTORS+i*812, arg if i in (0, 8, 24) and self.seed < 12 else i, 4)
        for i, value in enumerate(values):
            self.put(REC+124+4*i, bits(value), 4)
        for i, value in enumerate((32768, 32767, 65519)):
            self.put(REC+16+2*i, value, 2)
        for off, v in ((79, flags), (110, self.seed % 2), (115, 240+self.seed)):
            self.put(REC+off, v, 1)
        self.put(REC+60, 0x89abcdef, 4)
        self.put(REC+8, bits(-12.75), 4)
        self.events.clear()

    def record_call(self, target):
        count = {ENTRY: 3, MARK: 2, FIRST: 1, LOOKUP: 1, INDEX: 1}[target]
        self.calls.append((target, *self.arguments(count)))

    def hook(self, target):
        assert self.r[29] == STACK-16-self.frame
        value = {LOOKUP: REC if self.seed else 0, INDEX: -1 if self.seed & 1 else 8,
                 MARK: int(self.r[5] == (self.marked & MASK)), FIRST: self.first}[target]
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xbad00000 + reg
        self.f[:20] = [0xbad00000]*20
        for i in range(4):
            self.put(self.r[29]+4*i, 0xbad00000+i, 4)
        self.r[2] = value & MASK


class ScriptRecordQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 159)
        cls.window = words(cls.rom, VM, 31)

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        for pc, n in ((ENTRY, 159), (LOOKUP, 28), (INDEX, 17), (MARK, 29), (FIRST, 49)):
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        at = elf_slot_offset(elf, TABLE, 60)
        self.assertEqual(elf[at:at+60], self.rom[0x22cf58:0x22cf94])
        self.assertEqual(struct.unpack_from('>I', elf, at+8)[0], ENTRY)
        at = elf_slot_offset(elf, SWITCH, 68)
        self.assertEqual(struct.unpack_from('>17I', elf, at), tuple(ENTRY+4*i for i in OFFSETS))
        data, refs = payload(C/'build/src/game/generated_CBDB0.c.o', 'func_1509ED74')
        self.assertEqual(len(refs), 10)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1509ED74']
        self.assertEqual([int(r['offset'], 16)//4 for r in rows], [0, 8, 9, 18, 20, 50, 53, 158])

    def test_paths(self):
        visited = set()
        for case in CASES:
            guest = QueryGuest(self.code, self.window, case)
            before = guest.memory.copy()
            guest.run()
            result, trace = reference(*case)
            self.assertEqual(guest.calls, trace, case)
            self.assertEqual(guest.r[2], result, case)
            self.assertEqual({i: v for i, v in guest.memory.items() if i >= ARGS},
                             {i: v for i, v in before.items() if i >= ARGS})
            visited.update(guest.visits)
        # Both bnel paths execute the delay-slot constant or fall into an
        # immediate return. The second copies of "li at,2" cannot be reached.
        self.assertEqual(set(range(ENTRY, ENTRY+636, 4))-visited,
                         {ENTRY+4*i for i in (120, 141)})

    def test_native(self):
        owner = (C/'src/game/generated_CBDB0.c').read_text()
        start = owner.index('extern u8 D_800CC2D0[];')
        body = owner[start:owner.index('\n}', owner.index('s32 func_1509ED74(', start))+2]
        rows = []
        for case in CASES:
            key, arg, flags, marked, first, values = fixture(*case)
            guest = QueryGuest(self.code, self.window, case).run()
            trace = [v for call in guest.calls[1:] for v in call]
            fields = [case[0], case[1], key, arg, flags, marked, first,
                      *map(bits, values), guest.r[2], len(trace)]
            rows.append('{'+','.join(hex(v & MASK)+'u' for v in fields)+
                        ',{'+','.join(hex(v)+'u' for v in trace)+'}}')
        source = "#include <ultra64.h>\n" + body + """
typedef char QueryABI[__builtin_types_compatible_p(__typeof__(func_1509ED74),
                                                   s32(s32,s32,s32 *))?1:-1];
typedef struct {
    u32 cmd, seed, key, arg, flags, marked, first, a, b, c, result, count, trace[12];
} Input;
static const Input cases[] = {""" + ',\n'.join(rows) + """};
static const Input *row;
static u8 record[160] __attribute__((aligned(4)));
u8 D_800CC2D0[25*812] __attribute__((aligned(4)));
static u32 pos, failed;
static void check(u32 v) {
    if (pos >= row->count || row->trace[pos++] != v) failed = 1;
}
u8 *func_151149AC(u8 id) {
    check(0x151149ac); check(id);
    return id ? record : 0;
}
s32 func_15084000(s32 id) {
    check(0x15084000); check(id);
    return (row->seed & 1) ? -1 : 8;
}
s32 func_15114050(u8 *r, s32 index) {
    check(0x15114050); check(r == record ? 0x120000 : 0); check(index);
    return (u32)index == row->marked;
}
s32 func_151140C4(u8 *r) {
    check(0x151140c4); check(r == record ? 0x120000 : 0);
    return row->first;
}
static int run(void) {
    for (row=cases; row<cases+sizeof(cases)/sizeof(*row); row++) {
        s32 args[] = {row->key,row->cmd,row->arg};
        pos=failed=0;
        for (int i=0;i<25;i++) {
            *(u32 *)(D_800CC2D0+i*812) =
                (i==0 || i==8 || i==24) && row->seed<12 ? row->arg : (u32)i;
        }
        *(f32 *)(record+8)=-12.75f;
        *(s16 *)(record+16)=-32768;
        *(s16 *)(record+18)=32767;
        *(s16 *)(record+20)=-17;
        *(u32 *)(record+60)=0x89abcdef;
        record[79]=row->flags;
        record[110]=row->seed%2;
        record[115]=240+row->seed;
        *(u32 *)(record+124)=row->a;
        *(u32 *)(record+128)=row->b;
        *(u32 *)(record+132)=row->c;
        if ((u32)func_1509ED74(row->key & ~0xf000u, row->cmd, args) != row->result ||
            failed || pos!=row->count) return 1;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'query.c', Path(temp)/'query'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-fno-strict-aliasing', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
