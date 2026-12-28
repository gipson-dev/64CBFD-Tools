"""Check the current descriptor dispatcher, o32 call windows and allocator copy.

Run from the project root with a built US ELF and the local retail image.
The caller windows end at the return to each call site. The allocator test
passes all twelve observed bytes, including both unwritten padding bytes.
"""

import struct
import subprocess
import tempfile
import unittest
from itertools import product
from pathlib import Path

from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import (
    elf_slot_offset,
    symbol_rows,
)
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_gated_effect_buffer_constructor_oracle as alloc
from tools.tests.test_game_camera_ribbon_renderer_recovery import (
    STACK,
    CameraRibbonOracle,
)
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

R = Path(__file__).resolve().parents[2]
C = R / "conker"
SOURCE = "src/game/generated_1BA1D0.c"
NAME = "func_1518D1C0"
cases = {
    10: (75, "actor", 1, 7),
    11: (75, "actor", 0, 1),
    12: (75, "actor", 1, 7),
    1: (500, 1, 0, 1),
    2: (3000, 1, 1, 7),
    3: (200, 1, -1, 8),
    4: (200, 1, -1, 9),
    5: (3000, 0, -1, 2),
    6: (3000, 0, -1, 3),
    7: (3000, 0, -1, 4),
    8: (3000, 0, -1, 5),
    9: (3000, 0, -1, 6),
    13: ("value", "value", -1, 10),
    14: ("value", 1, -1, 11),
    15: ("value", "value", -1, 12),
    16: ("value", "value", -1, 13),
    17: (300, 1, -1, 14),
    18: ("value", 1, -1, 15),
}

sites = [
    0x15025654,
    0x15028020,
    0x15074E68,
    0x1514E53C,
    0x1514E5EC,
    0x1514E69C,
    0x1514E74C,
    0x1514E7FC,
    0x1514F480,
    0x1518E6A4,
    0x1518E70C,
    0x1519437C,
    0x151943F0,
    0x15194E18,
    0x15198740,
]


def block(pc, n):
    return list(struct.unpack_from(">%dI" % n, rom, pc - 0x14FD2B50))


ENTRY = 0x1518D1C0
ACTOR = 0x20000
ROOTS, DEPTH, NEXT, TABLE = 0x800DCE50, 0x800DD190, 0x800DD198, 0x800A7B14


class DispatchOracle(CameraRibbonOracle):
    def __init__(self, ws, k, v, action, phase, on, mode):
        m = {}
        for x, size in [
            (STACK - 72, 116),
            (ACTOR, 512),
            (ROOTS, 0x360),
            (TABLE, 72),
            (0x31000, 512),
        ]:
            m.update(dict.fromkeys(range(x, x + size), 0xAD))
        super().__init__(
            ws,
            m,
            phase=phase,
            entry=ENTRY,
            args=(ACTOR if mode != 3 else 0, k & 0xFFFFFFFF, v & 0xFFFFFFFF, action),
        )
        self.mode = mode
        self.depth = 4 if phase else -1
        self.put(ACTOR + 59, 131, 1)
        self.put(ACTOR + 458, on, 1)
        self.put(DEPTH, self.depth & 255, 1)
        for i, x in enumerate(rom[0x24C5D4:0x24C61C]):
            self.put(TABLE + i, x, 1)
        for i, x in enumerate((0xDEADBE8D, 0x3857, 0x543210)):
            self.put(STACK + phase + 16 + 4 * i, x, 4)
        for row in range(2):
            r = 0x31000 + 256 * row
            self.put(ROOTS + row * 416 + 132, r if mode != 2 else 0, 4)
            for i in range(3):
                addr = r + 64 * i
                self.put(addr + 8, addr + 64 if i != 2 else 0, 4)
                self.put(addr + 24, ACTOR if i == 0 else 0x23400, 4)
                self.put(addr + 28, 131 if i == 2 else 0, 1)
        self.events.clear()

    def record_call(self, pc):
        a = self.r[4]
        if pc == 0x1516972C:
            assert self.get(DEPTH, 1) == self.depth + 1
            self.calls.append((pc, a))
        else:
            assert pc == 0x1518E3C4 and a == self.r[29] + 60 and self.r[5] == 141
            self.calls.append((pc, bytes(self.get(a + i, 1) for i in range(12))))

    def hook(self, pc):
        if pc == 0x1516972C:
            p = self.r[4]
            self.put(p + 8, 0xDEAD0000, 4)
            if self.mode == 1 and p == 0x31000:
                self.put(NEXT + 4 * (self.depth + 1), 0, 4)
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBADC0000 + i
        self.r[2] = 0x52A30000 if pc == 0x1518E3C4 else 0x1234


def check(ws, c):
    k, v, a, p, on, m = c
    vm = DispatchOracle(ws, *c)
    vm.run()
    exp = []
    if m != 3 and a & 255 and m != 2:
        for i in (0x31000, 0x31080, 0x31100, 0x31180):
            if i == 0x31080 and m == 1:
                continue
            exp.append((0x1516972C, i))
    k = ((k + 32768) & 65535) - 32768
    yes = k in cases and m != 3
    if yes:
        w, f, mode, t = cases[k]
        if w == "value":
            w = v & 65535
        if f == "actor":
            f = int(bool(on))
        if f == "value":
            f = int(w != 999)
        exp.append(
            (
                0x1518E3C4,
                struct.pack(">IBBHBBBB", ACTOR, 131, 173, w, f, mode & 255, t, 173),
            )
        )
    assert vm.calls == exp, (c, vm.calls, exp)
    assert vm.get(DEPTH, 1) == (vm.depth & 255)
    assert vm.r[2] == (0x52A30000 if yes else 0)
    return vm


params = (13, 15, 11, 5, 5, 5, 5, 7, 5, 3, 4, 10, 12, 11, 11)


class Caller(DispatchOracle):
    def __init__(self, idx, ws, p, mode, on):
        k = params[idx]
        pc = sites[idx]
        start = pc - 40
        if idx in (11, 12):
            start = pc - 36
        if idx == 13:
            start = 0x15194DDC
        if idx == 14:
            start = pc - 32
        v = 999 if idx in (0, 1) else 0
        replace = int(idx not in (0, 1, 9, 10))
        super().__init__(ws, 0, 0, 0, p, on, mode)
        self.entry = start
        self.code.update(
            {
                start + 4 * i: w
                for i, w in enumerate(block(start, 2 + (pc - start) // 4))
            }
        )
        self.code = WindowCode(self.code, self)
        self.code.ends = (pc + 8,)
        self.code[pc + 8] = 0
        self.memory.update({STACK + i: 0xAD for i in range(44, 0x780)})
        sp = STACK + p
        actor = ACTOR if mode != 3 else 0
        self.r[16] = 0x311C0
        self.r[18] = actor
        self.r[23] = 0x800A1234
        self.r[4] = actor
        self.put(self.r[16] + 1, 123, 1)
        self.put(self.r[16] + 12, 141, 1)
        self.put(self.r[16] + 24, actor, 4)
        for offset in [40, 44, 48, 84]:
            self.put(sp + offset, actor, 4)
        self.priority = 141 if idx in (0, 1, 9, 10, 14) else 255
        if idx == 0:
            self.r[24] = 4
            self.r[3] = v
            self.r[2] = 141
            self.put(sp + 190, k, 2)
        if idx == 1:
            self.put(sp + 0x770, 141, 4)
            self.r[6] = v << 16
            self.put(self.r[16] + 5, k, 1)
        if idx == 13:
            self.r[14] = 0
        self.args_expected = [actor, k, v, replace, self.priority]
        self.hit = 0

    def record_call(self, pc):
        if pc == ENTRY:
            assert list(self.arguments(5)) == self.args_expected, (
                self.args_expected,
                self.arguments(5),
            )
            self.hit += 1
        elif pc == 0x1518E3C4:
            a = self.r[4]
            assert a == self.r[29] + 60 and self.r[5] == self.priority
            self.calls.append((pc, bytes(self.get(a + i, 1) for i in range(12))))
        else:
            super().record_call(pc)


class EffectDescriptorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global rom, target, raw, padded
        rom = (C / "conker.us.bin").read_bytes()
        target = block(ENTRY, 328)
        elf = (C / "build/conker.us.elf").read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        assert (
            syms["D_800DCE50"] == ROOTS
            and ROOTS + 2 * 416 == syms["D_800DD190"] == DEPTH
        )
        assert syms["jtbl_800A7B14"] == TABLE and syms["D_800DD198"] == NEXT
        for pc, size in [(ENTRY, 328), (alloc.ENTRY, 55)]:
            assert list(
                struct.unpack_from(
                    ">%dI" % size, elf, elf_slot_offset(elf, pc, 4 * size)
                )
            ) == block(pc, size)
        padded = list(bound_blob(*payload(C / ("build/" + SOURCE + ".o"), NAME), syms))
        assert padded == target
        with tempfile.TemporaryDirectory(dir=C / "build") as folder:
            obj = Path(folder) / "owner.o"
            cmd = "../ido/ido5.3_recomp/cc -c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 -woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR -I include/libc -I src/libultra/os -I src/libultra/audio -I src/libultra/io -O2 -g3 -mips2 -o32 -o".split()
            subprocess.run(
                [*cmd, obj.relative_to(C).as_posix(), SOURCE],
                cwd=C,
                check=True,
                capture_output=True,
            )
            # Two preset functions contribute 145 table entries each before
            # this switch. Bind its section-relative load to the retail table.
            body, refs = payload(obj, NAME)
            offset = 2 * 145 * 4
            assert struct.unpack_from(">H", body, 0x10E)[0] == offset
            raw = list(bound_blob(body, refs, {**syms, ".rodata": TABLE - offset}))
            assert len(raw) == 328
            assert [i for i in range(328) if raw[i] != target[i]] == list(range(50, 57))

            # Verify every destination before running the guest with retail data.
            start = parse_object(obj)[1][NAME]["value"]
            pool = sections(obj)
            entries = struct.unpack_from(">18I", pool[".rodata"][1], offset)
            relocs = dict(struct.iter_unpack(">II", pool[".rel.rodata"][1]))
            for i, dest in enumerate(entries):
                assert relocs[offset + 4 * i] == 0x102  # R_MIPS_32 against .text
                assert start <= dest < start + len(body) and dest % 4 == 0
                assert ENTRY + dest - start == struct.unpack_from(
                    ">I", rom, 0x24C5D4 + 4 * i
                )[0]

    def test_dispatch(self):
        seen = [set(), set()]
        count = 0
        for k in (0, -1, -32768, 32767, 19, 0x10003, *range(1, 19)):
            for j, (v, a, p, m) in enumerate(
                product(
                    (999, -32768, 0x103E7, 32767),
                    (0, 1, 0x100, 0x1FF),
                    (0, 8),
                    range(4),
                )
            ):
                c = k, v, a, p, 255 if (j // 4 + j // 32) % 2 else 0, m
                models = [check(ws, c) for ws in (target, raw)]
                for used, vm in zip(seen, models):
                    used.update(vm.visits)
                assert [
                    ev
                    for ev in models[0].events
                    if ev[0] == "W" and not STACK - 72 <= ev[1] < STACK + 40
                ] == [
                    ev
                    for ev in models[1].events
                    if ev[0] == "W" and not STACK - 72 <= ev[1] < STACK + 40
                ]
                count += 1

        assert count == 3072 and all(len(v) == 328 for v in seen)
        dead = []
        for i in (3, 21, 31, 60, 70, 81, 83, 88, 115):
            w = raw.copy()
            w[i] ^= 1 if i not in (21, 31, 83) else 4
            for k in (10, 11, 12, 1, 13, 18):
                try:
                    check(w, (k, 999, 1, 0, 1, 0))
                except (KeyError, IndexError, AssertionError):
                    dead.append(i)
                    break

        assert len(dead) == 9

    def test_call_windows(self):
        count = 0
        for i, p, m, on in product(range(15), (0, 8), range(4), (0, 255)):
            model = check(
                target,
                (
                    params[i],
                    999 if i in (0, 1) else 0,
                    int(i not in (0, 1, 9, 10)),
                    p,
                    on,
                    m,
                ),
            )
            for form in (raw, padded):
                x = Caller(i, form, p, m, on)
                saved = x.r[16:24].copy()
                try:
                    x.run()
                except WindowBoundary:
                    pass
                else:
                    raise AssertionError("caller failed to return")
                assert (
                    x.hit == 1
                    and x.r[2] == model.r[2]
                    and x.calls == model.calls
                    and x.r[16:24] == saved
                    and x.r[29] == STACK + p
                )
                count += 1

        self.assertEqual(count, 480)

    def test_descriptor_consumption(self):
        for k, kind, outcome, ws in product(
            range(1, 19), (149, 150), (0, 1), (raw, padded)
        ):
            descriptor = check(ws, (k, 999, 1, 0, 1, 0)).calls[-1][1]
            case = alloc.Case(kind=kind, priority=141, outcome=outcome)
            memory = alloc.fixture(case)
            memory[ACTOR + 4] = kind
            for j, b in enumerate(descriptor):
                memory[alloc.DESC + j] = b
            machine = alloc.Oracle(block(alloc.ENTRY, 55), memory.copy(), case)
            machine.run()
            alloc.verify(machine, memory, case)
            self.assertEqual(
                machine.copy_observations,
                [descriptor] if kind != 150 and outcome else [],
            )

    def test_native(self):
        s = (C / SOURCE).read_text()
        body = s[
            s.index(
                "typedef struct {\n    u8 *owner;\n    u8 ownerId;\n    s16 value;"
            ) : s.index("s32 func_1518FDC4(")
        ]
        start = s.index("s32 func_1518D1C0(")
        body += s[start : s.index("\n}", start) + 2]
        rows = []
        for k, v, on in product(
            (0, 19, -1, *range(1, 19)), (999, -32768, 32767), (0, 0xFE)
        ):
            vm = check(target, (k, v, 1, 0, on, 0))
            expected = [0, 0, 0, 0]
            if vm.r[2]:
                buf = vm.calls[-1][1]
                expected = [int.from_bytes(buf[6:8], "big"), *buf[8:11]]
            rows.append([k, v, on, int(bool(vm.r[2])), *expected])
        code = (
            """#include <ultra64.h>
#include "structs.h"
void func_1516972C(struct102 *);
"""
            + body
            + """
static const int tests[][8]="""
            + array(rows)
            + """;
u8 D_800DCE50[0x340] __attribute__((aligned(8)));
s8 D_800DD190;
void *D_800DD198[6];
static u8 actor[512],nodes[2][3][64] __attribute__((aligned(8)));
static const int *row;
static int fired,flag,clears,invalid,expectedDepth,skip;
void func_1516972C(struct102 *item) {
    int n=clears+(skip&&clears>=1);
    if (n>=4||D_800DD190!=expectedDepth+1||(u8*)item!=nodes[n/2][(n%2)*2]){invalid=1;return;}
    *(void **)((u8*)item+8)=NULL;
    if(skip&&!clears) D_800DD198[D_800DD190]=NULL;
    clears++;
}
void *func_1518E3C4(void *arg,u8 priority) {
    EffectDescriptor1518D1C0 *desc=arg;
    if (priority!=141 || desc->owner!=actor || desc->ownerId!=131 || D_800DD190!=expectedDepth)invalid=2;
    if ((u16)desc->value!=row[4]||desc->enabled!=row[5]||(u8)desc->mode!=row[6]||desc->kind!=row[7])invalid=3;
    ++fired;
    return flag ? (void*)0x52a30000 : NULL;
}
static int run(void) {
    if(sizeof(EffectDescriptor1518D1C0)!=12)return 5;
    for(unsigned r=0;r<sizeof(tests)/sizeof(*tests);r++)
    for(int mode=0;mode<4;mode++)
    for(int replace=0;replace<2;replace++)
    for(flag=0;flag<2;flag++) {
        row=tests[r];fired=invalid=clears=0;skip=mode==1;
        expectedDepth=flag?4:-1;D_800DD190=expectedDepth;
        actor[59]=131;actor[458]=row[2];
        for(int i=0;i<2;i++) {
            *(u8**)(D_800DCE50+416*i+132)=mode==2?NULL:nodes[i][0];
            for(int j=0;j<3;j++) {
                *(u8**)(nodes[i][j]+8)=j==2?NULL:nodes[i][j+1];
                *(u8**)(nodes[i][j]+24)=j==0?actor:NULL;
                nodes[i][j][28]=j==2?131:0;
            }
        }
        s32 out=func_1518D1C0(mode==3?NULL:actor,row[0],row[1],replace,141,87,NULL);
        if(invalid)return invalid;
        if(clears!=(replace && mode<2 ? 4-skip : 0))return 6;
        if(fired!=(row[3]&&mode!=3)||out!=(flag&&fired?0x52a30000:0))return 7;
        if(D_800DD190!=expectedDepth)return 8;
    }
    return 0;
}
"""
            + START
        )
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "provider.c"
            p.write_text(code)
            exe = Path(folder) / "verify"
            for opt in ("-O0", "-O2"):
                q = subprocess.run(
                    [
                        *native_command(opt),
                        "-mstackrealign",
                        "-fno-strict-aliasing",
                        str(p),
                        "-o",
                        str(exe),
                    ],
                    cwd=R,
                    capture_output=True,
                    text=True,
                )
                assert q.returncode == 0, q.stderr[:600]
                q = subprocess.run([str(exe)], timeout=8)
                assert q.returncode == 0
