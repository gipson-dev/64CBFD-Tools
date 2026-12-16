"""Check paired attachment updates through both callback table bases."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_point_transform_match import put

RECORD, OWNER, MATRIX = 0x30000, 0x50000, 0x60000
ENTRY, DISPATCH, TRANSFORM, FREE = 0x150FA1B8, 0x15149264, 0x15145EA4, 0x1516972C
TABLE, POINTS, SCALE = 0x8008A61C, 0x800A1CCC, 0x800A1D94
CHILDREN = (0x70000, 0x71000, 0x72000, 0x73000)


def word(mem, addr):
    return int.from_bytes(data(mem, addr, 4), 'big')


def result(index):
    return struct.pack('>3f', index*15.5, -index-12.25, 32.125+index)


class AttachmentMachine(FactoryOracle):
    def record_call(self, target):
        count = {ENTRY: 1, TRANSFORM: 4, FREE: 1}[target]
        self.calls.append((target, tuple(self.arguments(count))))

    def hook(self, target):
        if target == TRANSFORM:
            src, dst, matrix, count = self.calls[-1][1]
            assert (matrix, count) == (MATRIX+64, 4)
            for i in range(count):
                assert word(self.memory, src+4*i) == POINTS+12*i
                address = word(self.memory, dst+4*i)
                assert self.r[29] <= address <= self.r[29]+168-12
                for j, byte in enumerate(result(i)):
                    self.memory[address+j] = byte
            if self.mutate:
                put(self.memory, RECORD+14, 9, 2)
                put(self.memory, RECORD+48, 0)
        else:
            assert target == FREE
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.f[:20] = [0xA6000000+i for i in range(20)]


class AttachmentTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, size):
            start = elf_slot_offset(elf, addr, size)
            raw = elf[start:start+size]
            if raw != rom[off:off+size]:
                raise AssertionError(hex(addr))
            return raw

        def game(addr, words):
            return struct.unpack('>%dI' % words, original(addr, addr-0x15000000+0x2D4B0, words*4))

        cls.body = game(ENTRY, 172)
        cls.parent = game(DISPATCH, 45)
        cls.globals = {}
        for addr, offset, size in ((TABLE, 0x22F0DC, 4), (POINTS, 0x24678C, 48), (SCALE, 0x246854, 4)):
            cls.globals.update({addr+i: x for i, x in enumerate(original(addr, offset, size))})
        if word(cls.globals, TABLE) != ENTRY or word(cls.globals, SCALE) != 0x3FA72B03:
            raise AssertionError('callback or effect constant')

    def check(self, mask, life, mode, link=0, mutate=False):
        mem = {STACK+i: (i*17) & 255 for i in range(-1024, 128)}
        mem.update(self.globals)
        mem.update({RECORD+i: 0 for i in range(64)})
        put(mem, RECORD+14, life & 65535, 2)
        mem[RECORD+16], mem[RECORD+17] = (87, 255) if link == 1 else (255, 77)
        put(mem, RECORD+40, OWNER)
        mem[RECORD+44] = 0xAE
        put(mem, OWNER, int(mode != 'inactive'))
        mem[OWNER+59] = 0xAD if mode == 'stale' else 0xAE
        put(mem, OWNER+0x1D4, 0 if mode == 'hidden' else MATRIX)
        for i, addr in enumerate(CHILDREN):
            mem.update({addr+j: (13*i+17*j+0x7C) & 255 for j in range(0x178)})
            put(mem, RECORD+48+4*i, addr if mask & (1 << i) else 0)
            mem[addr+0x168] = 0xAA if mode == 'active' else 0xAB
            put(mem, addr+0x58, 0xFFFF8004 if mode == 'active' else 0xFFFF8007)
        want = dict(mem)
        code = {ENTRY+4*i: w for i, w in enumerate(self.body)} if link else {}
        vm = AttachmentMachine(self.parent if link else self.body, mem, entry=DISPATCH if link else ENTRY,
                               arguments=(RECORD,), connected=code)
        vm.mutate = mutate
        vm.run()
        calls = [(ENTRY, (RECORD,))] if link else []
        if mode in ('inactive', 'stale'):
            life = -1
            put(want, RECORD+14, 65535, 2)
        else:
            if mode == 'active':
                home = STACK-168-(24 if link else 0)
                calls.append((TRANSFORM, (home+92, home+76, MATRIX+64, 4)))
                if mutate:
                    put(want, RECORD+48, 0)
                    put(want, RECORD+14, 9, 2)
                    life = 9
            for i in range(4):
                addr = word(want, RECORD+48+4*i)
                if not addr:
                    continue
                if mode == 'active':
                    for j, byte in enumerate(result(i % 2)+result(2+i % 2)):
                        want[addr+0x34+j] = byte
                if i < 2:
                    want[addr+0x168] = 0xAB if mode == 'active' else 0xAA
                    put(want, addr+0x158, bits(0. if life < 10 else 6.))
                    put(want, addr+0x15C, bits(0. if life < 10 else 15.))
                else:
                    put(want, addr+0x58, 0xFFFF8002 if mode == 'active' else 0xFFFF8005)
                    put(want, addr+0x174, 0 if life < 10 else 0x3FA72B03)
        if link and life < 0:
            calls.append((FREE, (RECORD,)))
        self.assertEqual(vm.calls, calls)
        self.assertEqual(public(vm.memory), public(want))

    def test_attachment_pairs(self):
        for mask in range(16):
            for life in (-1, 9, 10, 32767):
                for mode in ('active', 'hidden', 'inactive', 'stale'):
                    self.check(mask, life, mode)

    def test_dispatch(self):
        for link in (1, 2):
            for mask in (0, 5, 10, 15):
                for mode in ('active', 'hidden', 'inactive', 'stale'):
                    self.check(mask, -1 if link == 1 else 10, mode, link, True)

    def test_native(self):
        src = (self.conker/'src/game/generated_126F60.c').read_text()
        # Keep the constructor's providers out of the callback-only executable.
        end = '} LinkedPayloadA1B8;'
        types = src[src.index('extern struct17 D_800A1CCC'):src.index(end)+len(end)]
        body = types + '\n' + src[src.index('void func_150FA1B8('):src.index('void func_1515D4D4(')]
        self.fixture = '#include <ultra64.h>\n#include "structs.h"\n' + body + DRIVER
        self.run_host(CASES)


DRIVER = r'''
static struct {
    struct260 header;
    u8 pad24[4];
    LinkedPayloadA1B8 payload;
} record;
static struct127 owner;
static LinkedChildA1B8 children[4];
static u8 matrix[128];
static int called, error;
struct17 D_800A1CCC, D_800A1CD8, D_800A1CE4, D_800A1CF0;
void func_15145EA4(struct17 **src, struct17 **dst, u8 *m, s32 count) {
    int i;
    called++;
    if (count != 4 || m != matrix+64 || src[0] != &D_800A1CCC || src[1] != &D_800A1CD8 ||
        src[2] != &D_800A1CE4 || src[3] != &D_800A1CF0) error = 1;
    for (i=0; i<4; i++) {
        dst[i]->unk0 = 10+i;
        dst[i]->unk4 = -15-i;
        dst[i]->unk8 = 30+i;
    }
}
'''

CASES = r'''
int mode, mask, i, life, active, visible, enabled;
void (*callback)(struct260 *) = func_150FA1B8;
if ((u8 *)&record.payload-(u8 *)&record != 40 || sizeof(record.payload) != 24 ||
    (u8 *)&children[0].state.flags-(u8 *)&children[0] != 0x168 ||
    (u8 *)&children[0].tail.scale-(u8 *)&children[0] != 0x174 ||
    (u8 *)&owner.unk1D4-(u8 *)&owner != 0x1D4) return 1;
record.payload.owner = &owner;
record.payload.identity = 0xAE;
for (mode=0; mode<4; mode++) for (mask=0; mask<16; mask++) for (life=9; life<=10; life++) {
    owner.interaction_state = mode != 3;
    owner.unique_id = mode == 2 ? 0 : 0xAE;
    owner.unk1D4 = mode == 1 ? NULL : (void *)matrix;
    called = error = 0;
    record.header.unkE = life;
    for (i=0; i<4; i++) {
        LinkedChildA1B8 *c = &children[i];
        if (i<2) record.payload.first[i] = mask & (1<<i) ? c : NULL;
        else record.payload.second[i-2] = mask & (1<<i) ? c : NULL;
        c->start.unk0 = c->end.unk8 = -1;
        c->state.flags = mode ? 0xAB : 0xAA;
        c->flags = mode ? 7 : 4;
        c->state.width = c->state.height = c->tail.scale = -1;
    }
    callback(&record.header);
    if (called != (mode == 0) || error || record.header.unkE != (mode >= 2 ? -1 : life)) return 2;
    for (i=0; i<4; i++) {
        LinkedChildA1B8 *c = &children[i];
        active = mode < 2 && (mask & (1<<i));
        visible = active && !mode;
        enabled = active && life >= 10;
        if (c->start.unk0 != (visible ? 10+(i&1) : -1) || c->end.unk8 != (visible ? 32+(i&1) : -1)) return 3;
        if (i<2) {
            if (c->state.flags != (active ? (visible ? 0xAB : 0xAA) : (mode ? 0xAB : 0xAA))) return 4;
            if (c->state.width != (enabled ? 6 : active ? 0 : -1) ||
                c->state.height != (enabled ? 15 : active ? 0 : -1)) return 5;
        } else {
            if (c->flags != (active ? (visible ? 2 : 5) : (mode ? 7 : 4))) return 6;
            if (c->tail.scale != (enabled ? 1.3060001f : active ? 0 : -1)) return 7;
        }
    }
}
'''
