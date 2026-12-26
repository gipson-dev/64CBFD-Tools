"""Exercise frame layer 22 via its real dispatcher and both record selectors."""
from pathlib import Path
import itertools
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_actor_record_gate_recovery as gate
from tools.tests import test_game_random_dispatch as native
from tools.tests.test_game_point_transform_match import put, read

ENTRY, PARENT, TABLE = 0x150F2A60, 0x151749F8, 0x8008CD04
SCENE, PTR, POST, CLOCK, PHASE = 0x70000, 0x800B0DF0, 0x800BE616, 0x800BE9E4, 0x800CBD4E
PRE = [(0x15165F70, ()), (0x15195FF0, (0xFFFFFFFF, 17)), (0x1510C8A8, ())]
AFTER = [(0x1517DE5C, ()), (0x151880C0, ())]
ARITY = {addr: len(args) for addr, args in PRE + AFTER}
ARITY[ENTRY] = 1


class LayerMachine(gate.Oracle):
    def record_call(self, target):
        if target in ARITY:
            self.calls.append((target, self.args(ARITY[target])))
        else:
            super().record_call(target)
        if target == gate.RESET:
            assert self.memory[0x800CC49A] == 0

    def hook(self, target):
        if target not in ARITY:
            return super().hook(target)
        assert target != ENTRY
        for i in range(4):
            put(self.memory, self.r[29] + i*4, 0xBB000000+i)
        for reg in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[reg] = 0xA5000000+reg


class FrameLayer22Tests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, words):
            start = elf_slot_offset(elf, addr, 4*words)
            data = elf[start:start+4*words]
            if data != rom[off:off+4*words]:
                raise AssertionError(hex(addr))
            return data

        cls.table = original(TABLE, 0x2317C4, 28)
        cls.parent = list(struct.unpack('>43I', original(PARENT, 0x1A1EA8, 43)))
        cls.body = list(struct.unpack('>139I', original(ENTRY, 0x11FF10, 139)))
        cls.helpers = {}
        for addr, off, size in ((gate.LOOKUP, 0x141E5C, 28), (gate.OVERLAY, 0x1C37C8, 6)):
            words = struct.unpack('>%dI' % size, original(addr, off, size))
            cls.helpers.update({addr+4*i: word for i, word in enumerate(words)})

    def check(self, body, enabled, state, mask, selector, value, present, phase, mode, delta=0):
        memory = gate.fixture(state, mask, selector, value, present, delta)
        # Bytes following the gate must not participate in its one-byte comparison.
        self.assertEqual(memory[gate.STATE+0x121], 0xA5)
        put(memory, PTR, SCENE)
        memory[SCENE+11] = 22 if enabled else 0
        memory[POST] = int(bool(phase))
        put(memory, 0x800B0E00, 0xFFFFFFFF)
        put(memory, 0x800B0E04, 17)
        put(memory, CLOCK, 3)
        put(memory, PHASE, 65530, 2)
        if mask == 2:
            put(memory, gate.BANK+4, 0)
        memory.update({TABLE+i: b for i, b in enumerate(self.table)})
        linked = {ENTRY+4*i: w for i, w in enumerate(body)}
        if mode == 0:
            linked.update(self.helpers)
        want, calls = gate.reference(memory, selector, value, present, delta, mode,
                                     actual_offsets=(mode == 0)) if enabled else (dict(memory), [])
        put(want, PHASE, 186, 2)
        view = (value ^ 0xA050ABCD) & 0xFFFFFFFF
        machine = LayerMachine(self.parent, memory, phase, delta, present, mode, linked, entry=PARENT)
        machine.r[5] = view
        before = machine.r[:]
        machine.run()
        expected = PRE + ([(ENTRY, (view,))] if enabled else []) + calls
        if not phase:
            expected += AFTER
        self.assertEqual(machine.calls, expected)
        self.assertEqual(machine.r[16:24]+machine.r[28:], before[16:24]+before[28:])
        self.assertEqual(gate.public(machine.memory), gate.public(want))
        return machine.visits

    def test_frame_callback(self):
        self.assertEqual(struct.unpack_from('>I', self.table, 22*4)[0], ENTRY)
        visited = set()
        for state, mask, selector, phase, present in itertools.product(
                (0, 1, 2), range(4), (0, 100, 125, 255), (0, 8), (False, True)):
            value = (0, 0x80000000, 0xFFFFFFFF, 0x12345678)[mask]
            visited.update(self.check(self.body, True, state, mask, selector, value, present, phase, 0))
        self.check(self.body, False, 2, 3, 125, 42, True, 0, 0)
        self.assertTrue(all(PARENT+i*4 in visited for i in range(43)))

    def test_reload_and_signed_delta(self):
        for mode, delta, mask in itertools.product(
                (1, 2, 3, 4), (-321, -160, -159, 0, 159, 160, 321), range(4)):
            self.check(self.body, True, 2, mask, 101, 0x80000000, True, 8, mode, delta)

    def test_native_offsets(self):
        src = (self.conker/'src/game/generated_11FF10.c').read_text()
        begin = src.rindex('typedef struct {', 0, src.index('} FrameLayerRecord2A60;'))
        body = src[begin:src.index('void func_150F2C8C(')]
        self.fixture = '#include <ultra64.h>\nstruct struct127;\nextern u8 D_800CC2D0[];\n' + body + DRIVER
        self.run_host(CASES)


DRIVER = r'''
static FrameLayerRecord2A60 records[4];
static u32 masks[4], pattern, error, events, lookups, writes, resets;
static u8 state[320], handles[8][32], *bank[4], *alternate[4];
static s32 object[200];
u8 D_800CC2D0[156*812] __attribute__((aligned(4)));
u8 *D_800CC5EC, D_800CC40C, D_800CC49A, **D_800BE4F0;
FrameLayerRecord2A60 *D_800DBEF4 = records;
u32 *D_800DBF94 = masks;

u8 *func_151149AC(u8 id) {
    if (id != 250-lookups || lookups >= 2) error = 1;
    return records[lookups++].bytes;
}
void func_15060F28(u8 *p, s32 n) {
    if (p != D_800CC2D0 + (D_800CC40C-100)*812 || n || events++ != 0) error = 2;
}
s32 func_15136C3C(u8 *p, u8 b, u8 c, u8 d, u8 e, u8 f, u8 g, s32 h) {
    if (p != D_800CC2D0 || b || c || d != 1 || e != 1 || f || g != 255 || h != 1 ||
        D_800CC49A || events++ != !!D_800CC40C) error = 3;
    resets++;
    return 0;
}
void func_10010630(u16 n, u8 *p, s32 c, s16 d, u16 e) {
    if (n != 0x627 || p != D_800CC2D0 || c != 28000 || d != 500 || e != 1000 ||
        events++ != 1U+!!D_800CC40C) error = 4;
}
void func_15145A50(u8 *p) {
    if (p != D_800CC2D0 || events++ != 2U+!!D_800CC40C) error = 5;
}
void func_1507CD64(struct struct127 *p, s32 n) {
    if ((u8 *)p != D_800CC2D0 || n != 6 || events++ != 3U+!!D_800CC40C) error = 6;
}
u8 *func_15083E90(u8 n) {
    if (n != 14 || events != resets*(4U+!!D_800CC40C)) error = 7;
    return (pattern & 8) ? (u8 *)object : NULL;
}
void func_15196318(u8 *p, s32 x, s32 y) {
    u32 v = (pattern & 8) ? (u32)object[0x2E4/4] : 0;
    u32 i = writes++;
    if (i >= 4 || p != ((pattern & 128) && i ? alternate[i] : bank[i])) error = 8;
    if ((u32)x != (i == 1 ? 0 : i == 3 ? 0U-v : v) || (u32)y != (i == 1 ? 0U-v : 0)) error = 9;
    if ((pattern & 128) && !i) D_800BE4F0 = alternate;
}
'''

CASES = r'''
u32 i, active, matched;
for (pattern = 0; pattern < 256; pattern++) {
    error = lookups = events = writes = resets = 0;
    for (i = 0; i < 4; i++) {
        masks[i] = 0x80 | ((pattern >> i) & 1);
        bank[i] = handles[i];
        alternate[i] = handles[i+4];
    }
    D_800BE4F0 = bank;
    D_800CC5EC = (pattern & 16) ? NULL : state;
    *(u8 **)(D_800CC2D0 + 0x31C) = D_800CC5EC;
    state[0x120] = !!(pattern & 32);
    state[0x121] = 0xFF;
    D_800CC40C = pattern & 4 ? 0 : pattern & 64 ? 255 : 100;
    D_800CC49A = 0xA5;
    object[0x2E4/4] = pattern & 64 ? (s32)0x80000000U : ((s32)pattern-128)*71;
    func_150F2A60((s32)pattern);
    active = !(pattern & 48);
    matched = active && (pattern & 3);
    if (error || lookups != (active ? (pattern & 1 ? 1U : 2U) : 0U) ||
        resets != matched || writes != 4*active || D_800CC49A != (matched ? 0 : 0xA5)) return 22;
}
'''
