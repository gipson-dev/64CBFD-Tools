"""Check player status resolution against the original instructions and native C."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as host
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_look_at_match import MatrixGuest

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN, ENTRY = 'func_1507D4F8', 0x1507D4F8
WRITE, READ, RESOLVE, SCENE, RESET = 0x15085710, 0x150859AC, 0x1507D1D8, 0x1501C730, 0x1509C3A0
MODE, MASK, COUNT, ACTIVE = 0x800BE616, 0x800D18A0, 0x800BE618, 0x8008FD94
STATE, SETTINGS = 0x320000, 0x330000
TYPES = """
typedef signed char s8;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef int s32;
typedef struct { u8 pad[0x84], unk84, other[0x9b], unk120; } struct126;
typedef struct {
    u8 pad[0xb2];
    u16 unkB2;
    u8 other[0x268];
    struct126 *unk31C;
    u8 pad2[12];
} struct127;
typedef struct { u8 pad[25], unk19; } struct102;
extern struct127 D_800CC2D0[26];
extern struct102 *D_800D2E4C;
extern s8 D_80087260, D_8008726C, D_8008FDA8, D_800BE618;
extern s32 D_8008FD94, D_800E0C20;
extern u16 D_8008FDBC, D_800D18A0;
extern u8 D_800BE3DF, D_800BE3E0, D_800BE616, D_800D18A8, D_800D2E43;
void func_15085710(s16, s16, s32);
s32 func_150859AC(s16, s16);
void func_1507D1D8(struct127 *);
"""


class ResolutionGuest(MatrixGuest):
    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 32:
            address = (self.r[rs] + ((w & 65535) ^ 32768) - 32768) & 0xFFFFFFFF
            self.r[rt] = ((self.get(address, 1) ^ 128) - 128) & 0xFFFFFFFF
        elif op == 0 and w & 63 == 4:
            self.r[w >> 11 & 31] = self.r[rt] << (self.r[rs] & 31) & 0xFFFFFFFF
        else:
            super().execute(w)

    def simulate(self, words, slot, status, mode, skip, flag, alternate, marked):
        actor = (0x800CC2D0 + slot*812) & 0xFFFFFFFF
        self.r[4] = slot & 0xFFFFFFFF
        sp = self.STACK - 48
        for p, v, n in [(0x8008FDBC, skip, 2), (MODE, mode, 1), (0x8008726C, 128, 1),
                        (0x80087260, 254, 1), (0x800E0C20, alternate, 1),
                        (0x800D2E4C, SETTINGS, 4), (SETTINGS+25, flag, 1),
                        (0x8008FDA8, alternate, 1), (0x800BE3DF, 129, 1), (0x800BE3E0, 254, 1),
                        (MASK, 0x4010, 2), (COUNT, 0, 1), (ACTIVE, 128, 1),
                        (actor+0x31C, STATE, 4), (STATE+132, marked, 1)]:
            self.put(p, v, n)
        pc = 0
        for _ in range(160):
            w = words[pc]
            self.visits.add(pc)
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 21):
                if op == 1:
                    assert rt == 0
                    take = signed(self.r[rs]) < 0
                else:
                    take = (self.r[rs] == self.r[rt]) == (op == 4)
                if take or op != 21:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + (w & 65535) if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = ENTRY+4*(pc+2)
                self.execute(words[pc+1])
                if op != 3:
                    break
                target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
                assert self.r[29] == sp
                count = {WRITE:3, READ:2, SCENE:5, RESET:0, RESOLVE:1}[target]
                args = self.r[4:4+min(count,4)]
                if count == 5:
                    args.append(self.get(sp+16, 4))
                self.events.append((target, *map(signed, args)))
                if target == RESET:
                    assert self.get(0x800D2E43,1) == 1
                    self.put(0x8008726C, 73, 1)
                if target == RESOLVE:
                    assert self.get(actor+178,2) == 0
                for i in (*range(1,16), 24, 25):
                    self.r[i] = 0xDEAD0000+i
                if target == READ:
                    self.r[2] = status
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('missing return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        narrow = ((slot & 65535) ^ 32768) - 32768
        calls = [] if skip else [(WRITE, narrow, 4, 1)]
        calls.append((READ, narrow, 3))
        writes = []
        if status:
            calls.append((WRITE, narrow, 5, -128))
            writes.append((actor+178, 2, 0))
            if mode:
                if alternate:
                    writes.append((STATE+288, 1, 10))
                else:
                    calls.append((RESOLVE, signed(actor)))
            else:
                writes.append((0x800D18A8, 1, 1))
                calls.append((SCENE, 2, -127, 254, 0, 0) if flag & 4 or alternate >= 128
                             else (SCENE, 1, 34, 0, 0, 0))
        else:
            if mode:
                writes.append((MASK,2,(0x4010 | 1 << (slot & 31)) & 65535))
            else:
                writes.extend([(0x800D2E43,1,1), (0x800D18A8,1,1)])
                calls.extend([(RESET,), (WRITE,narrow,5,73), (WRITE,narrow,2,-2), (SCENE,1,24,0,0,0)])
            if not marked:
                writes.append((ACTIVE, 1, 127))
            writes.extend([(STATE+288,1,10), (COUNT,1,255)])
        assert calls == self.events
        assert [(p,n) for p,n in self.writes if not sp <= p <= self.STACK] == [(p,n) for p,n,v in writes]
        for p,n,v in writes:
            assert self.get(p,n) == v
        return self.visits


class PlayerStatusResolutionTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (C/'src/game_A9D90.c').read_text()
        cls.fragment = TYPES + src[src.index('void func_1509C3A0(void);'):
                                   src.index('\n}', src.index('void func_1507D4F8('))+2] + '\n'
        (cls.path/'u.c').write_text(cls.fragment)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=cls.path, check=True)
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>151I', cls.rom, 0xAA9A8)

    def test_compiler_linked_callers_and_providers(self):
        for obj in (self.path/'u.o', C/'build/src/game_A9D90.c.o'):
            data, refs = payload(obj, FN)
            self.assertEqual(len(refs), 48)
            self.assertEqual(tuple(bound_blob(data, refs)), self.gold)
        elf = (C/'build/conker.us.elf').read_bytes()
        for address, words in [(ENTRY,151), (WRITE,167), (READ,68), (RESET,29),
                               (RESOLVE,200), (SCENE,76), (0x1506B370,16),
                               (0x1506D538,14), (0x1507CD64,253)]:
            size = words*4
            offset = elf_slot_offset(elf, address, size)
            rom = address-0x15000000+0x2D4B0
            self.assertEqual(elf[offset:offset+size], self.rom[rom:rom+size])
        for address, delay in [(0x1506B398,0), (0x1506D558,0x90843E78), (0x1507D0C8,0x8FA40030)]:
            self.assertEqual(struct.unpack_from('>II', elf, elf_slot_offset(elf,address,8)),
                             (0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF), delay))

    def test_retail_calls_stores_and_slot_widths(self):
        seen = set()
        # Out-of-array slots use sparse guest memory only, to distinguish the
        # full address calculation from the signed low halfword arguments.
        for case in itertools.product((0,1,15,25,0x18001), (0,255), (0,2), (0,1),
                                      (0,4), (0,1,128), (0,1)):
            seen.update(ResolutionGuest([0.,0.,0.]).simulate(self.gold, *case))
        # The branch-likely at 44 duplicates word 50 in its taken delay slot.
        self.assertEqual(self.gold[45], self.gold[50])
        self.assertEqual(set(range(151))-seen, {50})

    def test_native_resolution(self):
        self.fixture = self.fragment + r"""
struct127 D_800CC2D0[26];
static struct126 state;
static struct102 settings;
struct102 *D_800D2E4C=&settings;
s8 D_80087260, D_8008726C, D_8008FDA8, D_800BE618;
s32 D_8008FD94, D_800E0C20;
u16 D_8008FDBC, D_800D18A0;
u8 D_800BE3DF, D_800BE3E0, D_800BE616, D_800D18A8, D_800D2E43;
static int slot, status, mode, stage, error, alternate, flag;

void func_15085710(s16 index, s16 field, s32 value) {
    if (index!=slot) error=1;
    if (stage==0 && !D_8008FDBC && field==4 && value==1) stage=1;
    else if (stage==2 && status && field==5 && value==-128) stage=3;
    else if (stage==4 && !status && field==5 && value==73 && D_800D18A8) stage=5;
    else if (stage==5 && field==2 && value==-2) stage=6;
    else error=2;
}
s32 func_150859AC(s16 index, s16 field) {
    if (index!=slot || field!=3 || stage!=!D_8008FDBC) error=3;
    D_800BE616=mode;
    stage=2;
    return status;
}
void func_1507D1D8(struct127 *actor) {
    if (stage!=3 || actor!=&D_800CC2D0[slot] || actor->unkB2) error=4;
    stage=7;
}
void func_1509C3A0(void) {
    if (stage!=2 || !D_800D2E43 || D_800D18A8) error=5;
    D_8008726C=73;
    stage=4;
}
void func_1501C730(s32 op, s32 scene, s32 channel, s32 a, s32 b) {
    if (!D_800D18A8 || a || b) error=6;
    if (status) {
        if (stage!=3 || D_800CC2D0[slot].unkB2) error=7;
        if (flag || alternate<0) {
            if (op!=2 || scene!=-127 || channel!=254) error=8;
        } else if (op!=1 || scene!=34 || channel) error=9;
    } else if (stage!=6 || op!=1 || scene!=24 || channel) error=10;
    stage=8;
}
"""
        self.run_host(r"""
        if (sizeof(struct127)!=812) return 11;
        for (slot=0;slot<26;slot++)
        for (status=0;status<2;status++)
        for (mode=0;mode<2;mode++)
        for (flag=0;flag<2;flag++)
        for (alternate=-1;alternate<=1;alternate++)
        for (int skip=0;skip<2;skip++)
        for (int marked=0;marked<2;marked++) {
            struct127 *actor=&D_800CC2D0[slot];
            actor->unk31C=&state;
            actor->unkB2=0xbeef;
            state.unk84=marked;
            state.unk120=123;
            settings.unk19=flag?4:1;
            D_8008FDBC=skip;
            D_800BE616=!mode;
            D_8008FDA8=alternate;
            D_8008726C=-128;
            D_80087260=-2;
            D_800BE3DF=129;
            D_800BE3E0=254;
            D_800D18A8=D_800D2E43=stage=0;
            D_800D18A0=0x4010;
            D_800BE618=-128;
            D_8008FD94=0x12345678;
            D_800E0C20=0x12345678;
            *(s8 *)&D_8008FD94=-128;
            *(s8 *)&D_800E0C20=alternate;
            func_1507D4F8(slot);
            if (error) return error;
            int last=!mode ? 8 : !status ? 2 : alternate ? 3 : 7;
            if (stage!=last || actor->unkB2!=(status?0:0xbeef)) return 12;
            if (state.unk120!=(!status || (mode && alternate)?10:123)) return 13;
            if (D_800BE618!=(status?-128:127)) return 14;
            if (D_800D18A0!=(u16)(0x4010|(!status && mode?1u<<slot:0))) return 15;
            if (D_800D18A8!=!mode || D_800D2E43!=(!status && !mode)) return 16;
            s32 expected=0x12345678;
            *(s8 *)&expected=(!status && !marked)?127:-128;
            if (D_8008FD94!=expected) return 17;
        }
        """)
