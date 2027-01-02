"""Verify the quad update, relocation guards and native state."""

import hashlib
import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x150E1D14
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_10EF60.c"
NAME = "func_150E1D14"


import random


def quad_schedule(raw, refs):
    """Rebuild the retail spill layout and delay slots from compact IDO code."""
    import struct

    w = struct.unpack(">754I", raw)
    order = list(range(754))
    # Use the count already in v0. Fall through the common count reload after emission.
    assert w[87] == w[544] and w[15] == 0
    assert w[496:498] == (0x13000029, 0)
    order[87] = 15
    order[108:112] = [109, 108, 111, 110]
    # Rematerialize the zero pitch component, then spill the Y component before yaw scaling.
    assert w[561] & 65535 == w[558] & 65535 == 280
    order[555:564] = [556, 555, 557, 558, 555, 560, 559, 563, 562]
    order[574:637] = [
        607,
        575,
        576,
        611,
        581,
        574,
        577,
        580,
        578,
        579,
        582,
        *range(583, 635),
    ]
    order[638] = 635
    assert len(order) == 754
    out = [w[i] for i in order]
    dest = {4 * i: refs[4 * j] for i, j in enumerate(order) if 4 * j in refs}

    def change(i, shift, src, dst):
        assert out[i] >> shift & 31 == src, (i, shift, src)
        out[i] += (dst - src) << shift

    assert out[86] >> 26 == 20
    out[86] -= 16 << 26
    for i in range(108, 112):
        src = w[order[i]] >> 16 & 31
        assert src in (9, 10)
        change(i, 16, src, 19 - src)
    for i in (110, 112, 119, 342):
        out[i] -= 4 if i != 110 else 8
    for i in (120, 338):
        out[i] -= 8
    for i in (198, 201):
        out[i] += 4
    for i in (219, 224):
        out[i] -= 4
    change(561, 6, 8, 6)
    change(574, 16, 12, 6)
    change(575, 6, 6, 10)
    change(577, 16, 12, 6)
    out[577] += 12
    change(578, 11, 8, 6)
    change(582, 6, 10, 4)
    change(582, 11, 6, 10)
    change(583, 16, 6, 10)
    change(584, 6, 4, 8)
    change(585, 11, 8, 6)
    change(585, 16, 6, 10)
    change(588, 11, 10, 4)
    change(588, 16, 4, 8)

    def rename(i, roles):
        op = out[i] >> 26
        fields = (
            [16]
            if op in (49, 57)
            else [11]
            if op == 17 and (out[i] >> 21 & 31) == 4
            else [6, 11, 16]
            if op == 17 and out[i] >> 21 & 31 != 8
            else []
        )
        for s in fields:
            r = out[i] >> s & 31
            if r in roles:
                change(i, s, r, roles[r])

    for i in range(589, 605):
        rename(i, {10: 4, 4: 8, 8: 6, 6: 10})
    for i in (607, 616, 619, 639, 646):
        rename(i, {12: 16})
    for i in (607, 613, 616):
        out[i] += 12
    rename(609, {12: 6})
    change(612, 6, 12, 10)
    change(612, 11, 12, 6)
    rename(613, {12: 10})
    for i in range(621, 636):
        rename(i, {8: 4, 4: 10, 6: 8, 10: 6, 2: 0})
    for i in (629, 635):
        out[i] -= 2
    rename(638, {4: 10})
    for i in (644, 646, 648):
        rename(i, {2: 0})
    rows = []
    for i, (x, y) in enumerate(zip(w, out)):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * i][0]) if 4 * i in dest else "-"
        if x != y or before != after:
            note = "Normalize quad update spills and floating-point scheduling"

            rows.append(
                f"generated_10EF60,func_150E1D14,0x{i * 4:X},0x{x:08X},0x{y:08X},{before},{after},{note},,,false"
            )
    return rows, out, dict(sorted(dest.items()))


def replay(code, k, coverage=None, capture=None, real_math=None):
    import unicorn.mips_const as r
    from unicorn import (
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
        UC_MODE_BIG_ENDIAN,
        UC_MODE_MIPS32,
        Uc,
    )

    rng = random.Random(k)
    pick = rng.choice
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    for p, n in [(0, 0x200000), (0x10000000, 0x40000), (0x15000000, 0x200000)]:
        u.mem_map(p, n)
    start = 0x150E1D14
    put = u.mem_write
    put(start, code)

    def w(p, f, *args):
        put(p & 0x1FFFFFFF, struct.pack(">" + f, *args))
        if capture is not None:
            buf = struct.pack("<" + f, *args)
            capture.extend(struct.pack("<II", p, len(buf)) + buf + bytes(-len(buf) % 4))

    def rd(p, n=4):
        return bytes(u.mem_read(p & 0x1FFFFFFF, n))

    def word(p):
        return int.from_bytes(rd(p), "big")

    def reg(i):
        return u.reg_read(i) & 0xFFFFFFFF

    def ret(x):
        u.reg_write(r.UC_MIPS_REG_V0, x)

    def fl(x):
        u.reg_write(r.UC_MIPS_REG_F0, int.from_bytes(struct.pack(">f", x), "big"))

    q = 0x20000
    actor = 0x800CC2D0 + 812
    aim = 0x800D9960
    m = k % 32
    player = 255 if m in (9, 10, 11, 12, 13, 14, 15, 16) else k % 4
    w(q + 0x90, "h", 0 if m == 0 else 100)
    w(
        q + 0x94,
        "15f",
        5,
        8,
        15,
        0.25,
        -0.5,
        pick([0, 1, 5, 50]),
        pick([0, 1, 10]),
        5,
        8,
        pick([13, 60, -30]),
        3,
        pick([1, 60]),
        0,
        0,
        0,
    )
    w(
        q + 0xD0,
        "bxhhhhBB",
        int(m < 25),
        pick([0, 8]),
        2,
        pick([0, 3]) if m in (5, 6, 7) else (-2 if m < 25 else 1),
        35,
        4 if m == 4 else 5,
        k % 2,
    )
    w(
        q + 0xDC,
        "IhBB",
        0 if m in (2, 27) else actor,
        8 if m == 1 else pick([7, -1]),
        2,
        pick([0, 0, 1]),
    )
    w(q + 0xE4, "6f", 8, 4, 3, -5, 4, 21)
    w(
        q + 0xFC,
        "BBB",
        pick([0, 1, 3]),
        0 if m in (9, 10, 11, 12) else pick([0, 0, 1, 2]),
        pick([0, 1, 1, 2]),
    )
    w(actor + 0x84, "H", 7)
    w(actor + 0x3B, "B", 5)
    w(actor + 0x1D4, "I", 0 if m == 3 else 0x30000)
    w(actor + 0x127, "B", player)
    w(actor + 0x76, "H", 500)
    w(actor + 0x31C, "I", 0x32000)
    w(0x32012, "h", 100)
    w(actor + 0x1D1, "b", -4)
    w(
        aim + 28 * (k % 4),
        "hbB6f",
        401 if m in (17, 18) else 400,
        2 if m == 19 else -4,
        70,
        31,
        -8,
        64,
        0,
        1,
        0,
    )
    w(0x800BE9E4, "I", 2)
    w(0x800BE616, "B", int(k % 5 == 0))
    w(0x800DBE3C, "I", 0x34000)
    w(0x800DBE4C, "I", 3)
    w(0x800DBE5C, "I", 0 if m == 11 else 0x35000)
    w(0x35000, "III", 54, 76, 87)
    capture = None
    events = []
    draws = 0

    def hook(cpu, pc, size, data):
        nonlocal draws
        a, b, c, e = [reg(r.UC_MIPS_REG_A0 + i) for i in range(4)]
        x, y = reg(r.UC_MIPS_REG_F12), reg(r.UC_MIPS_REG_F14)
        sp = reg(r.UC_MIPS_REG_SP)

        def args(n):
            return tuple(word(sp + i * 4) for i in range(4, n))

        def event(*vals):
            events.append((pc, *vals))

        if pc == 0x1516972C:
            event(a)
        elif pc == 0x150A7960:
            event(a, b, c, e, *args(7))
            for p, v in zip(args(7), [b, c, e]):
                w(p, "I", v)
        elif pc == 0x151EF610:
            draws += 1
            v = (k * 17 + draws * 31) % 127
            event(v)
            ret(v)
        elif pc == 0x150AD900:
            event(a, word(b), word(b + 4), word(b + 8))
            fl(2.5)
        elif pc == 0x15049148:
            event(a, b)
            w(c, "fff", 0, 5, 0)
        elif pc == 0x15048F58:
            event(*(word(p + i) for p in [a, b] for i in (0, 4, 8)))
            w(c, "fff", -7, 3, 2)
        elif pc == 0x150E1AB0:
            event(a, b, c, e, *args(28))
        elif pc == 0x10010F88:
            event(a, b, c, e, *args(10))
        elif pc == 0x1505A184:
            event(a, b, c, e, *args(6))
            for p, v in zip([e, *args(6)], [3, 4, 5]):
                w(p, "f", v)
        elif pc == 0x150AC9C0:
            st = args(15)
            event(x, y, c, e, *st[:2], st[3], *st[7:])
            w(st[2], "I", 0x34000 + (48 if m == 12 else 12))
            for p, v in zip(st[4:7], [5, 7, -8]):
                w(p, "f", v)
            ret(int(m != 10))
        elif pc == 0x1510F8CC:
            event(a)
            ret(a & 31)
        elif pc == 0x150484A0:
            event(x, y)
            fl(0.25)
        elif pc in (0x150AD78C, 0x150AD780):
            event(x)
            if real_math is None:
                fl(0 if pc == 0x150AD78C else 1)
        elif pc == 0x150E1570:
            event(a, b, c, e, *args(9))
        elif pc == 0x150E4550:
            event(x, y, c, e, *args(7))
        else:
            raise ValueError(pc)

    for pc in (
        0x1516972C,
        0x150A7960,
        0x151EF610,
        0x150AD900,
        0x15049148,
        0x15048F58,
        0x150E1AB0,
        0x10010F88,
        0x1505A184,
        0x150AC9C0,
        0x1510F8CC,
        0x150484A0,
        0x150AD78C,
        0x150AD780,
        0x150E1570,
        0x150E4550,
    ):
        w(pc, "II", 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if real_math is not None:
        put(0x150AD780, real_math[0])
        put(0x9F710, real_math[1])
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - start) // 4),
            begin=start,
            end=start + len(code) - 4,
        )
    u.reg_write(r.UC_MIPS_REG_A0, q)
    u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
    u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
    u.emu_start(start, 0x15000040, count=5000)
    assert reg(r.UC_MIPS_REG_PC) == 0x15000040 and reg(r.UC_MIPS_REG_SP) == 0x180000
    return events, rd(q, 256)


def expected(slot, k, cases):
    events, obj = replay(slot, k, capture=cases)
    cases.extend(bytes(4))
    out = bytearray()
    for ev in events:
        out.extend(struct.pack("<" + "I" * len(ev), *ev))
    obj = bytearray(obj)
    for width, offsets in [
        (2, [0x90, 0xD2, 0xD4, 0xD6, 0xD8, 0xE0]),
        (4, [*range(0x94, 0xD0, 4), 0xDC, *range(0xE4, 0xFC, 4)]),
    ]:
        for i in offsets:
            obj[i : i + width] = obj[i : i + width][::-1]
    return out + obj


def native(slot, body):
    total = 512
    cases = bytearray(struct.pack("<I", total))
    want = [expected(slot, k, cases) for k in range(total)]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "candidate.h").write_bytes(body.encode())
        (t / "cases.bin").write_bytes(cases)
        (t / "test.c").write_bytes(
            (Path(__file__).parent / "fixtures/quad_update_150e1d14.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.arena=0x20000,--section-start=.globals=0x800b0000",
                "-fno-math-errno",
                "-Wa,-I," + tmp,
                str(t / "test.c"),
                "-o",
                str(t / "test"),
            ]
            subprocess.run(cmd, cwd=ROOT, check=True)
            got = subprocess.check_output([str(t / "test")])
            off = 0
            for k, row in enumerate(want):
                actual = got[off : off + len(row)]
                if actual != row:
                    raise ValueError(
                        k,
                        len(row),
                        [
                            (i, x, y)
                            for i, (x, y) in enumerate(zip(row, actual))
                            if x != y
                        ][:12],
                    )
                off += len(row)
            assert off == len(got)
            report[opt] = [total, off, hashlib.sha256(got).hexdigest()]
            print(opt, report[opt])
        candidate = (t / "candidate.h").read_text()
        for field, mut in [
            ("texture = 67;", "texture = 68;"),
            ("dz *= 0.5f;", "dz *= 0.25f;"),
            ("q->zeroE3 = 3;", "q->zeroE3 = 4;"),
        ]:
            assert field in candidate
            (t / "candidate.h").write_text(candidate.replace(field, mut))
            subprocess.run(cmd, cwd=ROOT, check=True)
            diff = subprocess.check_output([str(t / "test")])
            mismatches = sum(a != b for a, b in zip(diff, got))
            assert mismatches, field
            report[field] = mismatches
            print(field, mismatches)


def compile_candidate(body, original=None):
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    text = (C / SOURCE).read_text()
    assert text.count(original or body) == 1
    if original:
        text = text.replace(original, body, 1)
    make = subprocess.check_output(
        ["make", "-n", "-W", SOURCE, "build/" + SOURCE + ".o"], cwd=C, text=True
    )
    (args,) = [
        shlex.split(line)
        for line in make.splitlines()
        if line.startswith("../ido/") and line.endswith(".paired.compact " + SOURCE)
    ]
    assert "-Wo,-norlodrstropt" in args
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "quad.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(
            args[:-3] + ["-o", str(obj), str(src)],
            cwd=C,
            check=True,
            capture_output=True,
        )
        raw, refs = payload(obj, NAME)
    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rows, adjusted, reloc = quad_schedule(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">754I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x10F1C4:0x10FD8C]
        assert struct.pack(">754I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">754I", *bound_blob(padded, bindings, symbols, elf_order=True))
            == retail
        )
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at : at + len(retail)] == retail
    return struct.pack(f">{len(words)}I", *words)


@unittest.skipUnless(
    sys.platform.startswith("linux")
    and find_spec("unicorn")
    and ROM.is_file()
    and (C / "build/conker.us.elf").is_file(),
    "requires Linux, Unicorn and the built US checkout",
)
class QuadUpdate(unittest.TestCase):
    def test_replay(self):
        rom = ROM.read_bytes()
        slot = rom[0x10F1C4:0x10FD8C]
        self.assertEqual(struct.unpack_from(">I", rom, 0x2301A4)[0], ENTRY)
        text = (C / SOURCE).read_text()
        start = text.rindex("typedef struct {", 0, text.index("} QuadAimE1D14;"))
        body = text[
            start : text.index("\n}", text.index("void func_150E1D14(", start)) + 2
        ]
        code = compile_candidate(body)
        header = text[
            text.index("typedef struct {") : text.index("} QuadFactoryRecordE1AB0;")
            + len("} QuadFactoryRecordE1AB0;")
        ]
        header += (
            "\nf32 func_150484A0(f32,f32);\n"
            + text[
                text.index("void func_150E1AB0(") : text.index(
                    " {", text.index("void func_150E1AB0(")
                )
            ]
            + ";\n"
        )
        native(slot, header + body)
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        elf = (C / "build/conker.us.elf").read_bytes()
        off = elf_slot_offset(elf, 0x8009F710, 64)
        math = (rom[0xDAC30:0xDAD60], elf[off : off + 64])
        coverage = set()
        calls = 0
        for k in range(1024):
            a = replay(slot, k, coverage, real_math=math)
            b = replay(code, k, real_math=math)
            assert a == b, k
            calls += len(a[0])
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">754I", code), struct.unpack(">754I", slot)
                )
            ),
            668,
        )
        self.assertEqual((calls, len(coverage)), (8804, 749))
