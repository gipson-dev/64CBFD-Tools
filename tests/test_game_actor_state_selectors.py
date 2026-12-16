"""Actor state slot 3 and the script selectors driven by dispatcher slot 4."""

import csv
import itertools
import struct
import tempfile
import unittest
from pathlib import Path
from typing import NamedTuple

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests import test_game_random_dispatch as native

ENTRY, DISPATCH = 0x150EB1C0, 0x15130230
QUERY, WRITE = 0x1509BE40, 0x1509BFB0
SAVE, RESTORE, CHANGE = 0x15123934, 0x151239CC, 0x151254F4
ACTOR, MODEL, CONTEXT = 0x30000, 0x31000, 0x32000
SWITCH, HEIGHT, TABLE = 0x80088A90, 0x800A1480, 0x80089670


class Case(NamedTuple):
    enabled: int
    active: int
    state: int
    held: int
    success: int
    final: int
    mutate: int
    phase: int


def cases():
    return itertools.starmap(Case, itertools.product(
        (0, -1), (0, 2), (8, 256), (0, 3), (0, 1), (0, -2), (0, 1), (0, 8)))


def fixture(c):
    memory = {STACK+i: (i+57) & 255 for i in range(-256, 256)}
    memory.update({ACTOR+i: (i*13+31) & 255 for i in range(0x700)})
    for offset, value in ((0x2c, c.state), (0x6c8, c.held), (0x84, 0x2000a2),
                          (0x3d0, MODEL), (0x5f0, 0x20)):
        put(memory, ACTOR+offset, value)
    memory[MODEL+0x65] = 0
    memory[ACTOR+0x23d] = 0xf3
    put(memory, HEIGHT, 0x44098000)
    put(memory, SWITCH, 7)
    put(memory, TABLE+16, ENTRY)
    put(memory, 0x800b0df0, CONTEXT)
    memory[CONTEXT+15] = 4
    return memory


def helper(memory, c, target, ordinal):
    if target == QUERY:
        if c.mutate and ordinal == 3:
            put(memory, ACTOR+0x84, 0x80004022)
        return (0x41, c.enabled, c.active, c.final)[ordinal] & 0xffffffff
    if target == WRITE and ordinal == 4 and c.mutate:
        put(memory, ACTOR+0x2c, 0)
        put(memory, ACTOR+0x6c8, 0)
    if target in (SAVE, RESTORE):
        if c.mutate:
            memory[MODEL+0x65] = 0xff
            memory[ACTOR+0x23d] = 4
            put(memory, ACTOR+0x84, 0x12340003)
            put(memory, HEIGHT, 0x3f800000)
        return c.success
    if target == CHANGE and c.mutate:
        put(memory, ACTOR+0x5f0, 0x80000031)
        put(memory, ACTOR+0x190, 0x41200000)
    return 0xdecafbad


def expected(memory, c):
    mem, calls, counts = memory.copy(), [], {}

    def call(target, *args):
        ordinal = counts.get(target, 0)
        counts[target] = ordinal+1
        calls.append((target, args))
        return helper(mem, c, target, ordinal)

    selector = call(QUERY, 0, 0x2006, 0xb7)
    enabled = call(QUERY, 0, selector | 0x2000, 0xbc)
    active = call(QUERY, 0, 0x2000, 0xbb)
    if enabled and active:
        for key in range(0x405d, 0x4062):
            call(WRITE, 0, key, 1)
        if read(mem, ACTOR+0x2c) != 256 and read(mem, ACTOR+0x6c8) == 0:
            if call(SAVE, ACTOR, 8, 0, 0, 3):
                put(mem, ACTOR+0x84, (read(mem, ACTOR+0x84) & ~2) | 0x1100004)
                put(mem, ACTOR+0x674, 0)
                call(CHANGE, ACTOR, (mem[MODEL+0x65]-1) & 0xffffffff)
                put(mem, ACTOR+0x5f0, read(mem, ACTOR+0x5f0) | 16)
            for off, value in ((0x134, 0), (0x348, 0x43a00000), (0x34c, 0x43a00000),
                               (0x374, read(mem, HEIGHT)), (0x190, 0x43340000)):
                put(mem, ACTOR+off, value)
            put(mem, SWITCH, 1)
            call(WRITE, 0, 0x405c, 0)
    else:
        if call(RESTORE, ACTOR, 3):
            put(mem, ACTOR+0x190, 0)
            call(CHANGE, ACTOR, mem[ACTOR+0x23d])
            put(mem, ACTOR+0x5f0, read(mem, ACTOR+0x5f0) & ~16)
            put(mem, ACTOR+0x674, 0)
            put(mem, SWITCH, 0)
        for key in range(0x405c, 0x4062):
            call(WRITE, 0, key, int(key == 0x405c))
        flag = call(QUERY, 1, 0x4040, 6, 0x9000)
        put(mem, ACTOR+0x84, (read(mem, ACTOR+0x84) & ~128) | (128 if flag else 0))
    return mem, calls


class ActorGuest(FactoryOracle):
    def __init__(self, code, dispatch, c):
        connected = {ENTRY+i*4: w for i, w in enumerate(code)}
        super().__init__(dispatch, fixture(c), c, entry=DISPATCH, arguments=(ACTOR, 3),
                         connected=connected)
        self.counts = {}

    def record_call(self, target):
        if target == ENTRY:
            assert tuple(self.arguments(1)) == (ACTOR,)
            return
        size = {SAVE: 5, RESTORE: 2, CHANGE: 2, WRITE: 3, QUERY: 3+int(self.r[4] == 1)}
        self.calls.append((target, tuple(self.arguments(size[target]))))

    def hook(self, target):
        ordinal = self.counts.get(target, 0)
        self.counts[target] = ordinal+1
        result = helper(self.memory, self.case, target, ordinal)
        for i in range(4):
            self.put(self.r[29]+4*i, 0xabab0000+i, 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xcdcd0000+i
        self.f[:20] = [0xbad00000]*20
        self.r[2] = result


class ActorStateSelectorTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2]
        cls.conker = cls.root/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>154I', rom, 0x118670))
        cls.dispatch = struct.unpack_from('>17I', rom, 0x15d6e0)
        cls.slot = rom[0x118670:0x1188e0]

    def test_dispatch_and_state(self):
        visited = set()
        for c in cases():
            guest = ActorGuest(self.code, self.dispatch, c)
            want, calls = expected(guest.memory, c)
            # The dispatcher spills its second argument into the incoming home area.
            put(want, STACK+c.phase+4, 3)
            before, fp = guest.r[:], guest.f[:]
            guest.run()
            visited.update(guest.visits)
            self.assertEqual(guest.calls, calls, c)
            self.assertEqual(guest.r[16:24]+guest.r[28:], before[16:24]+before[28:], c)
            self.assertEqual(guest.f[20:], fp[20:], c)
            for m in (want, guest.memory):
                for address in range(STACK+c.phase-72, STACK+c.phase):
                    m.pop(address, None)
            self.assertEqual(guest.memory, want, c)
        # The taken branch-likely uses its delay load and skips the duplicate
        # at word 145. The other path branches past the entire clear block.
        self.assertEqual([i for i in range(154) if ENTRY+4*i not in visited], [145])

    def test_retail_slot_and_registration(self):
        elf = (self.conker/'build/conker.us.elf').read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols['func_150EB1C0'], ENTRY)
        for address, data in ((ENTRY, self.slot), (DISPATCH, struct.pack('>17I', *self.dispatch)),
                              (TABLE+16, struct.pack('>I', ENTRY)), (HEIGHT, struct.pack('>f', 550))):
            pos = elf_slot_offset(elf, address, len(data))
            self.assertEqual(elf[pos:pos+len(data)], data)
        blob, refs = payload(self.conker/'build/src/game/generated_118670.c.o', 'func_150EB1C0')
        self.assertEqual((len(blob), len(refs)), (616, 26))
        self.assertEqual(bound_blob(blob, refs, symbols), self.code)
        with (self.conker/'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_150EB1C0' for r in csv.DictReader(f)))

    def test_native_state_changes(self):
        self.fixture = (self.conker/'src/game/generated_118670.c').read_text() + r'''
static struct108 actor;
static struct127 model;
static int enabled, active, success, finalFlag, saves, restores, changes, reads, writes, error;
s32 D_80088A90;
f32 D_800A1480;

s32 func_1509BE40(s32 count, ...) {
    __builtin_va_list ap;
    int selector, key, extra = 0, i = reads++;
    __builtin_va_start(ap, count);
    selector = __builtin_va_arg(ap, int);
    key = __builtin_va_arg(ap, int);
    if (count) extra = __builtin_va_arg(ap, int);
    __builtin_va_end(ap);
    if (i == 0 && !count && selector == 0x2006 && key == 0xb7) return 0x53;
    if (i == 1 && !count && selector == 0x2053 && key == 0xbc) return enabled;
    if (i == 2 && !count && selector == 0x2000 && key == 0xbb) return active;
    if (i == 3 && count == 1 && selector == 0x4040 && key == 6 && extra == 0x9000 && writes == 6) {
        actor.unk84 = 0x43 | (finalFlag ? 0 : 0x80);
        return finalFlag;
    }
    error = 1;
    return 0;
}
void func_1509BFB0(s32 count, s32 selector, s32 value, ...) {
    int i = writes++;
    if (reads != 3 || count) error = 2;
    if (enabled && active) {
        if (selector != (i == 5 ? 0x405c : 0x405d+i) || value != (i < 5)) error = 3;
        if (i == 5 && (D_80088A90 != 1 || actor.unk190 != 180 || actor.unk374 != 550)) error = 4;
    } else if (selector != 0x405c+i || value != (i == 0) || !restores) error = 5;
}
s32 func_15123934(struct108 *a, s32 state, s32 x, s32 y, s32 slot) {
    if (a != &actor || state != 8 || x || y || slot != 3 || writes != 5) error = 6;
    saves++;
    a->unk84 = 0x4002;
    return success;
}
s32 func_151239CC(struct108 *a, s32 slot) {
    if (a != &actor || slot != 3 || writes || reads != 3) error = 7;
    restores++;
    a->unk23D = 0xfe;
    return success;
}
void func_151254F4(struct108 *a, s32 index) {
    if (a != &actor || !success) error = 8;
    if (saves) {
        if (a->unk84 != 0x1104004 || a->unk674 != 0 || index != model.unk65-1) error = 9;
    } else if (a->unk190 != 0 || index != 254) error = 10;
    changes++;
    a->unk5F0 = saves ? 0x41 : 0x51;
}
'''
        self.run_host(r'''
int i, enter, blocked;
for (i = 0; i < 128; i++) {
    enabled = i & 1; active = i & 2; success = i & 4; finalFlag = i & 8;
    actor.unk2C = i & 16 ? 256 : 0;
    actor.unk6C8 = i & 32;
    actor.unk3D0 = &model; model.unk65 = i & 64 ? 255 : 0;
    actor.unk84 = 2; actor.unk134 = 9; actor.unk5F0 = 7;
    actor.unk190 = actor.unk674 = actor.unk348 = actor.unk34C = actor.unk374 = -1;
    D_80088A90 = 5; D_800A1480 = 550;
    saves = restores = changes = reads = writes = error = 0;
    enter = enabled && active;
    blocked = actor.unk2C == 256 || actor.unk6C8;
    func_150EB1C0(&actor);
    if (error) return error;
    if (saves != (enter && !blocked) || restores != !enter ||
        changes != ((saves || restores) && success)) return 11;
    if (reads != (enter ? 3 : 4) || writes != (enter && blocked ? 5 : 6)) return 12;
    if (enter && !blocked) {
        if (actor.unk134 || actor.unk348 != 320 || actor.unk34C != 320 ||
            actor.unk374 != 550 || actor.unk190 != 180 || D_80088A90 != 1) return 13;
    } else if (actor.unk134 != 9 || actor.unk348 != -1 || actor.unk34C != -1 ||
               actor.unk374 != -1 || actor.unk190 != (restores && success ? 0 : -1) ||
               D_80088A90 != (restores && success ? 0 : 5)) return 14;
    if (!enter && actor.unk84 != (finalFlag ? 0xc3 : 0x43)) return 15;
    if (actor.unk5F0 != (changes ? (enter ? 0x51 : 0x41) : 7) ||
        actor.unk674 != (changes ? 0 : -1)) return 16;
}
''')


if __name__ == '__main__':
    unittest.main()
