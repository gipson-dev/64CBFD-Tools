"""Verify the text window tick, jump table and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x1516AA70
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_197C20.c"
NAME = "func_1516AA70"


import hashlib


def guards(raw, refs):
    # The compiler schedules the state store in the outgoing branch delay.
    # Retail stores first, leaving a nop and advancing all later targets.
    w = struct.unpack(">786I", raw)
    assert w[658] >> 16 == 0x1000 and w[659] >> 26 == 40 and w[33] == 0
    order = [*range(658), 659, 658, 33, *range(660, 786)]
    out = [w[j] for j in order]
    dest = {4 * i: refs[4 * j] for i, j in enumerate(order) if 4 * j in refs}
    for i in (20, 30, 32, 40, 43, 91, 202, 280, 282, 342, 354, 356, 464, 551, 652, 654):
        assert i + 1 + (out[i] & 65535) in (779, 782, 661)
        out[i] += 1
    # IDO places this jump table directly after the clamp scale literal.
    assert (
        dest[180] == [("R_MIPS_HI16", ".rodata")]
        and dest[188] == [("R_MIPS_LO16", ".rodata")]
        and out[47] & 65535 == 4
    )
    dest[180] = [("R_MIPS_HI16", "jtbl_800A6CD8")]
    dest[188] = [("R_MIPS_LO16", "jtbl_800A6CD8")]
    out[47] -= 4
    # The three fading components share one conversion temporary.
    for i in range(685, 724):
        op = out[i] >> 26
        shifts = (
            [16]
            if op in (17, 40) and (op == 40 or (out[i] >> 21 & 31) < 8)
            else [21, 16, 11]
            if op == 0
            else []
            if op == 17
            else [21, 16]
        )
        for shift in shifts:
            if out[i] >> shift & 31 == 2:
                out[i] += (12 - 2) << shift
    rows = []
    j = 0
    for i, x in enumerate(w):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * j][0]) if 4 * j in dest else "-"
        extra = "0x00000000" if j == 659 else ""
        if x != out[j] or before != after or extra:
            rows.append(
                f"generated_197C20,func_1516AA70,0x{i * 4:X},0x{x:08X},0x{out[j]:08X},{before},{after},Bind text state table and normalize advance delay and closing alpha temporary,{extra},{'-' if extra else ''},false"
            )
        j += 1 + bool(extra)
    assert j == len(out)
    return rows, out, dest


def table_for(obj):
    from tools.pad_generated_object import parse_object

    _, functions, _ = parse_object(obj)
    offset = functions[NAME]["value"]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "mips-linux-gnu-objcopy",
                "-O",
                "binary",
                "-j",
                ".rodata",
                str(obj),
                tmp + "/pool",
            ],
            check=True,
        )
        data = Path(tmp + "/pool").read_bytes()
    assert len(data) == 144 and data[:4] == struct.pack(">f", 0.01)
    indices = [v - offset for v in struct.unpack_from(">32I", data, 4)]
    assert all(v % 4 == 0 and 0 <= v < 786 * 4 for v in indices)
    return struct.pack(">32I", *(ENTRY + v for v in indices))


def replay(code, k, table, coverage=None, capture=None):
    import random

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
    start = ENTRY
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
    request = 0x21000
    player = 0x22000
    callback = 0x15001000
    put(0xA6CD8, table)
    state = pick([1, 2, 4, 8, 16, 32, 32, 64, 64, 128, 128]) if k >= 256 else k
    flags = (
        pick([0, 2])
        | pick([0, 0, 0x400])
        | pick([0, 0, 0x100, 0x200, 0x300])
        | pick([0, 0x4000])
        | pick([0, 16, 48, 80, 144, 176])
    )
    count = pick([1, 2, 5])
    segment = pick([0, count - 1, -1])
    slot = pick([0, 1, 2, 3])
    w(
        q + 13,
        "BBBIBBhh7B",
        k % 3,
        0,
        flags & 15,
        request,
        pick([0, 0, 0, 1]),
        state,
        pick([0, 1, 3, 4]) if state == 8 else pick([0, 1, 5, 10, 180]),
        pick([0, 1, 4, 5, 10]),
        37,
        1,
        2,
        3,
        k % 3,
        0,
        segment & 255,
    )
    w(q + 36, "I4f", 0x26000, pick([0, 0.25, 0.75, 1]), 0.25, 2, 3)
    w(q + 64, "2f", 55, 66)
    w(q + 92, "2f", -10, 21)
    w(request, "IIBB", flags, 12, count, slot)
    w(request + 38, "H", pick([0, 30, 90, 65535]))
    w(request + 43, "B", int(k % 17 == 0))
    w(request + 44, "I", 0 if k % 3 == 0 else callback)
    w(0x800DBFF0, "I", player)
    w(player + 0x6CC, "H", 0x1234)
    w(0x800C35EA, "B", k % 2)
    w(0x800A6D58, "f", 1 / 3)
    w(0x800BE9A4, "f", pick([0.5, 1, 2]))
    w(0x800BE9A0, "B", pick([1, 2, 4]))
    w(0x800BE710, "H", pick([0, 0x4000, 0x8000, 0xC000]))
    w(0x800D1994, "B", 1)
    for j in range(4):
        w(0x800CC4B3 + j * 812, "B", 1)
    capture = None
    events = []

    def hook(cpu, pc, size, data):
        a, b, c, e = [reg(r.UC_MIPS_REG_A0 + i) for i in range(4)]
        if pc == 0x1516972C:
            events.append((pc, a, word(request), rd(request + 8, 1)[0]))
        elif pc == 0x1516CC58:
            events.append((pc, a, word(q + 40), rd(q + 21, 1)[0]))
            w(q + 92, "f", 123.5)
        elif pc == 0x150428D4:
            events.append((pc, a))
            for p, v in zip([b, c, e], [117, 23, 9]):
                w(p, "I", v)
        elif pc == 0x1516C878:
            events.append((pc, a, b, c))
            ret(0x27000 + b * 16)
        elif pc == callback:
            events.append((pc, a, b, c, word(a)))
            if k % 7 == 0:
                w(a, "I", word(a) | 0x100)
        elif pc == 0x151F2CDC:
            events.append((pc, k % 2))
            ret(k % 2)
        else:
            raise ValueError(pc)

    for pc in (0x1516972C, 0x1516CC58, 0x150428D4, 0x1516C878, callback, 0x151F2CDC):
        w(pc, "II", 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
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
    u.emu_start(start, 0x15000040, count=20000)
    assert reg(r.UC_MIPS_REG_PC) == 0x15000040 and reg(r.UC_MIPS_REG_SP) == 0x180000
    return events, rd(q, 116) + rd(request, 48) + rd(player + 0x6CC, 2) + rd(
        0x800D1994, 1
    ) + b"".join(rd(0x800CC4B3 + j * 812, 1) for j in range(4))


def expected(slot, k, cases, table):
    events, state = replay(slot, k, table, capture=cases)
    cases.extend(bytes(4))
    out = bytearray()
    for ev in events:
        out.extend(struct.pack("<" + "I" * len(ev), *ev))
    obj = bytearray(state[:164])
    for width, fields in [
        (2, [22, 24, 116 + 38]),
        (4, [16, 36, 40, 44, 48, 52, 64, 68, 92, 96, 112, 116, 120, 160]),
    ]:
        for i in fields:
            obj[i : i + width] = obj[i : i + width][::-1]
    return (
        out
        + obj
        + struct.pack("<6I", int.from_bytes(state[164:166], "big"), *state[166:])
    )


def native(slot, body, table):
    total = 1024
    cases = bytearray(struct.pack("<I", total))
    want = [expected(slot, k, cases, table) for k in range(total)]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "candidate.h").write_bytes(body.encode())
        (t / "cases.bin").write_bytes(cases)
        (t / "test.c").write_bytes(
            (
                Path(__file__).parent / "fixtures/text_window_tick_1516aa70.c"
            ).read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.arena=0x20000,--section-start=.globals=0x800a0000",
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
            ("D_800BE9A0 * 45", "D_800BE9A0 * 44"),
            ("w->state = 128;", "w->state = 129;"),
            ("w->timer = 10;", "w->timer = 9;"),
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
        if line.startswith("../ido/")
        and line.endswith(" " + SOURCE)
        and "-Wo,-rege,3" not in line
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "window.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(
            args[:-3] + ["-o", str(obj), str(src)],
            cwd=C,
            check=True,
            capture_output=True,
        )
        raw, refs = payload(obj, NAME)
        own = table_for(obj)
    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    symbols[".rodata"] = 0x800A6CD4
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rows, adjusted, reloc = guards(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">787I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x197F20:0x198B6C]
        assert struct.pack(">787I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">787I", *bound_blob(padded, bindings, symbols, elf_order=True))
            == retail
        )
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at : at + len(retail)] == retail
    return struct.pack(f">{len(words)}I", *words), own


@unittest.skipUnless(
    sys.platform.startswith("linux")
    and find_spec("unicorn")
    and ROM.is_file()
    and (C / "build/conker.us.elf").is_file(),
    "requires Linux, Unicorn and the built US checkout",
)
class TextWindowTick(unittest.TestCase):
    def test_replay(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        elf = (C / "build/conker.us.elf").read_bytes()
        at = elf_slot_offset(elf, 0x800A6CD8, 128)
        table = elf[at : at + 128]
        rom = ROM.read_bytes()
        slot = rom[0x197F20:0x198B6C]
        self.assertEqual(struct.unpack_from(">I", rom, 0x230FDC)[0], ENTRY)
        text = (C / SOURCE).read_text()
        start = text.index("s32 func_151F2CDC(void);")
        body = text[
            start : text.index("\n}", text.index("void func_1516AA70(", start)) + 2
        ]
        code, other = compile_candidate(body)
        self.assertEqual(
            [
                v + (4 if v >= ENTRY + 660 * 4 else 0)
                for v in struct.unpack(">32I", other)
            ],
            list(struct.unpack(">32I", table)),
        )
        native(slot, body, table)
        coverage = set()
        calls = 0
        for k in range(2048):
            a = replay(slot, k, table, coverage)
            b = replay(code, k, other)
            self.assertEqual(a, b, k)
            calls += len(a[0])
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">786I", code), struct.unpack(">787I", slot)
                )
            ),
            642,
        )
        self.assertEqual((calls, len(coverage)), (3322, 669))
