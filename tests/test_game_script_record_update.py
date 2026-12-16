"""Script record update through the retail VM type table and the 19-way switch."""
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
ENTRY, VM, ARGS, REC = 0x1509e900, 0x150ae12c, 0x110000, 0x120000
TABLE, SWITCH, PRESETS = 0x800884d4, 0x8009f3f0, 0x80088c90
LOOKUP, INDEX, POINT, EFFECT, SEND = 0x151149ac, 0x15086d48, 0x15086cbc, 0x150e4928, 0x15173c90
OFFSETS = (21, 30, 34, 80, 118, 134, 138, 147, 160, 171, 175, 197, 50, 203, 211, 226, 250, 274, 277)
CASES = [(cmd, seed) for cmd in (*range(20), -1, 0x7fffffff, -0x80000000) for seed in range(24)]
MASK = 0xffffffff
TOP = 0x7fffffff
KEEP = 0x78000000
PRESET = [(0x12345678, 55, 511), (0, 0xaa55fe12, -3), (1234, 87, 0)]
FRAME = STACK-16-64
NODES = 0x210000


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


def fixture(cmd, seed):
    key = 0x81233500 | (seed if seed != 23 else 255)
    fields = [0, 1, -1, -32768, 0x12345678, TOP, -0x80000000, 32767,
              KEEP, KEEP+1, KEEP-64, KEEP+64, KEEP+65, KEEP-65, -12345, 255]
    args = [fields[(seed+i*5) % len(fields)] for i in range(3)]
    if cmd in (2, 3, 4, 14, 15, 16) and seed >= 16:
        for i in range(3):
            args[i] = (KEEP if cmd == 3 else TOP) if seed & (1 << i) else i-3
    if cmd == 10:
        args[0] = seed % 3
    if cmd == 12:
        args[0] = (4, 9, 0x10203, 4)[seed % 4]
    return key, args


def reference(cmd, seed, native=False):
    key, (x, y, z) = fixture(cmd, seed)
    record = bytearray([0x5a]*160)
    if seed & 1:
        record[56:60] = bytes(4)
    record[114] = key & 255
    calls = [(ENTRY, key & ~0xf000, cmd & MASK, ARGS), (LOOKUP, key & 255)]
    if not seed:
        return 0, calls, record

    def put(pos, value, size=4):
        data = (value & ((1 << (8*size))-1)).to_bytes(size, 'little' if native else 'big')
        record[pos:pos+size] = data

    if cmd == 0:
        record[110] = 0
        if not seed & 1:
            record[111] |= 15
    elif cmd == 1:
        record[110] = 1
    elif cmd in (2, 3, 4, 14, 15, 16):
        base = {2: 16, 3: 124, 4: 124, 14: 90, 15: 96, 16: 0}[cmd]
        width = 2 if cmd in (2, 14) else 4
        for i, v in enumerate((x, y, z)):
            if cmd == 3:
                if bits(v) == bits(KEEP):
                    continue
                v = bits(v / 65536.)
            elif v == TOP:
                continue
            elif cmd in (15, 16):
                v = bits(v)
            put(base+width*i, v, width)
    elif cmd == 5:
        put(60, x)
    elif cmd == 6:
        record[115] = 0x58 | (x & 3)
    elif cmd == 7:
        record[115] = 0x5e if x else 0x5a
    elif cmd == 8:
        put(60, (x << 16) | 0x5a5a)
        put(124, y)
    elif cmd == 9:
        calls.append((EFFECT, REC))
    elif cmd == 10:
        a, b, mode = PRESET[x]
        put(56, a)
        put(120, b)
        put(146, mode, 1)
    elif cmd == 11:
        calls.append((SEND, x & MASK, y & MASK, key & 255))
    elif cmd == 12:
        index = {4: 0, 9: 1}.get(x, 255)
        calls.extend([(INDEX, x), (POINT, index, FRAME+56, FRAME+52, FRAME+48)])
        if index != 255:
            coords = ((-32768, 32767, -91), (17, -32, 111))[index]
        elif native:
            return 1, calls, record
        else:
            coords = (seed+1, seed-31, 200-seed)
        for i, v in enumerate(coords):
            put(16+2*i, v + (y if i == 1 else 0), 2)
    elif cmd == 13:
        put(79, (0x5a & ~y) | x, 1)
    elif cmd == 17:
        put(136, x, 2)
    elif cmd == 18:
        put(138, x, 1)
    return int(0 <= cmd <= 8 or cmd == 12), calls, record


class UpdateGuest(CameraRibbonOracle):
    def __init__(self, code, window, case, providers=None):
        cmd, self.seed = case
        key, args = fixture(*case)
        memory = dict.fromkeys(range(STACK-160, STACK+32), 0x5a)
        for base, size in ((ARGS, 20), (TABLE+8, 4), (SWITCH, 76), (REC, 160),
                           (PRESETS, 36), (NODES, 32), (0x80087290, 2), (0x800d2350, 4)):
            memory.update(dict.fromkeys(range(base, base+size), 0x5a))
        connected = {VM+4*i: w for i, w in enumerate(window)}
        connected.update({ENTRY+4*i: w for i, w in enumerate(code)})
        for pc, body in (providers or {}).items():
            connected.update({pc+4*i: w for i, w in enumerate(body)})
        super().__init__(window, memory, entry=VM, args=(ARGS,), connected=connected)
        self.r[23] = self.before[23] = self.r[31]
        for i, x in enumerate((key, cmd, *args)):
            self.put(ARGS+4*i, x & MASK, 4)
        self.put(TABLE+8, ENTRY, 4)
        for i, off in enumerate(OFFSETS):
            self.put(SWITCH+4*i, ENTRY+4*off, 4)
        for i, values in enumerate(PRESET):
            for j, value in enumerate(values):
                self.put(PRESETS+12*i+4*j, value & MASK, 4)
        self.put(REC+114, key & 255, 1)
        if self.seed & 1:
            self.put(REC+56, 0, 4)
        self.put(0x80087290, 2, 2)
        self.put(0x800d2350, NODES, 4)
        for i, point in enumerate(((-32768, 32767, -91, 4), (17, -32, 111, 9))):
            for j, value in enumerate(point):
                self.put(NODES+i*16+j*2, value & 65535, 2)
        for i, value in enumerate((self.seed+1, self.seed-31, 200-self.seed)):
            self.put(FRAME+56-4*i, bits(value), 4)
        self.events.clear()

    def execute(self, word):
        if word & 0xfc0007ff == 0x27:  # NOR, including the mask complement
            self.r[word >> 11 & 31] = ~(self.r[word >> 21 & 31] | self.r[word >> 16 & 31]) & MASK
            self.r[0] = 0
        else:
            super().execute(word)

    def record_call(self, target):
        count = {ENTRY: 3, INDEX: 1, POINT: 4, LOOKUP: 1, EFFECT: 1, SEND: 3}[target]
        self.calls.append((target, *self.arguments(count)))

    def hook(self, target):
        assert self.r[29] == FRAME
        assert target in (LOOKUP, EFFECT, SEND)
        value = (REC if self.seed else 0) if target == LOOKUP else 0xbadcafe
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xbad00000 + reg
        self.f[:20] = [0xbad00000]*20
        for i in range(4):
            self.put(FRAME+4*i, 0xbad00000+i, 4)
        self.r[2] = value


class ScriptRecordUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 285)
        cls.window = words(cls.rom, VM, 26)
        cls.providers = {INDEX: words(cls.rom, INDEX, 19), POINT: words(cls.rom, POINT, 35)}

    def test_paths(self):
        visited = set()
        for case in CASES:
            guest = UpdateGuest(self.code, self.window, case, self.providers)
            before = guest.memory.copy()
            guest.run()
            result, trace, record = reference(*case)
            self.assertEqual(guest.calls, trace, case)
            self.assertEqual(guest.r[2], result, case)
            before.update({REC+i: b for i, b in enumerate(record)})
            self.assertEqual({i: v for i, v in guest.memory.items() if i >= ARGS},
                             {i: v for i, v in before.items() if i >= ARGS}, case)
            visited.update(guest.visits)
        # Command 7 returns or branches past the duplicated delay-slot load.
        self.assertEqual(set(range(ENTRY, ENTRY+1140, 4))-visited, {ENTRY+155*4})

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        for pc, n in ((ENTRY, 285), (VM, 26), (LOOKUP, 28), (INDEX, 19), (POINT, 35),
                      (SEND, 28), (0x1509ed74, 159)):
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        at = elf_slot_offset(elf, TABLE, 60)
        self.assertEqual(elf[at:at+60], self.rom[0x22cf94:0x22cfd0])
        self.assertEqual(struct.unpack_from('>I', elf, at+8)[0], ENTRY)
        at = elf_slot_offset(elf, SWITCH, 76)
        self.assertEqual(elf[at:at+76], self.rom[0x243eb0:0x243efc])
        self.assertEqual(struct.unpack_from('>19I', elf, at), tuple(ENTRY+4*i for i in OFFSETS))
        data, refs = payload(C/'build/src/game/generated_CBDB0.c.o', 'func_1509E900')
        self.assertEqual(len(refs), 9)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        # Only the call and record argument are pinned for this unfinished effect.
        self.assertEqual(self.code[171:175], [0x0d43924a, 0x00e02025, 0x1000006a, 0x00001025])
        self.assertEqual(words(self.rom, EFFECT, 3)[2], 0x00809825)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1509E900']
        self.assertEqual([int(r['offset'], 16)//4 for r in rows], [16, 18, 84, 88, 89])

    def test_native(self):
        owner = (C/'src/game/generated_CBDB0.c').read_text()
        start = owner.rindex('typedef struct {', 0, owner.index('} ScriptRecordPreset;'))
        body = owner[start:owner.index('\n}', owner.index('s32 func_1509E900(', start))+2]
        rows = []
        for cmd, seed in CASES:
            key, args = fixture(cmd, seed)
            result, trace, expected = reference(cmd, seed, native=True)
            calls = [v for call in trace[1:] for v in (call[:2] if call[0] == POINT else call)]
            fields = [cmd, seed, key, *args, result, len(calls)]
            rows.append('{'+','.join(hex(v & MASK)+'u' for v in fields)+
                        ',{'+','.join(hex(v)+'u' for v in calls)+'},{'+
                        ','.join(map(str, expected))+'}}')
        source = "#include <ultra64.h>\nu8 *func_151149AC(u8);\n" + body + """
typedef char UpdateABI[__builtin_types_compatible_p(__typeof__(func_1509E900),
                                                    s32(s32,s32,s32 *))?1:-1];
typedef struct {
    u32 cmd, seed, key, x, y, z, result, count, trace[10];
    u8 expected[160];
} Input;
static const Input cases[] = {""" + ',\n'.join(rows) + """};
static const Input *row;
static u8 record[160] __attribute__((aligned(4)));
ScriptRecordPreset D_80088C90[] = {{0x12345678,55,511}, {0,0xaa55fe12,-3}, {1234,87,0}};
static u32 pos, failed;
static void check(u32 v) {
    if (pos >= row->count || row->trace[pos++] != v) failed = 1;
}
u8 *func_151149AC(u8 id) {
    check(0x151149ac); check(id);
    return id ? record : 0;
}
s32 func_15086D48(s32 id) {
    check(0x15086d48); check(id);
    return id==4 ? 0 : id==9 ? 1 : 255;
}
s32 func_15086CBC(s32 i, f32 *x, f32 *y, f32 *z) {
    check(0x15086cbc); check(i);
    if (!x || !y || !z || x==y || x==z || y==z) failed=1;
    if (i<0 || i>1) return 0;
    *x=i ? 17 : -32768;
    *y=i ? -32 : 32767;
    *z=i ? 111 : -91;
    return 1;
}
s32 func_150E4928(u8 *r) {
    check(0x150e4928); check(r==record ? 0x120000 : 0);
    return -1;
}
void func_15173C90(s32 a, s32 b, s32 id) {
    check(0x15173c90); check(a); check(b); check(id);
}
static int run(void) {
    for (row=cases; row<cases+sizeof(cases)/sizeof(*row); row++) {
        s32 args[] = {row->key, row->cmd, row->x, row->y, row->z};
        pos=failed=0;
        for (unsigned i=0;i<160;i++) record[i]=0x5a;
        if (row->seed & 1) *(s32 *)(record+56)=0;
        record[114]=row->key;
        if ((u32)func_1509E900(row->key & ~0xf000u, row->cmd, args) != row->result ||
            failed || pos!=row->count) return 1;
        for (unsigned i=0;i<160;i++) if (record[i]!=row->expected[i]) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'update.c', Path(temp)/'update'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-fno-strict-aliasing', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
