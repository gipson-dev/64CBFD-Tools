"""Verify the ring strip renderer, literal pool and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x150C8DB8
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_F5800.c"
NAME = "func_150C8DB8"


import hashlib


def schedule(raw, refs):
    w = struct.unpack(">763I", raw)
    order = list(range(227))
    order[20:24] = [23, 20, 21, 22]
    order[65:68] = [67, 65, 66]
    # Reuse the following strip's base reload and index calculation for strip zero.
    order.extend(
        [
            227,
            228,
            237,
            230,
            231,
            232,
            233,
            240,
            241,
            236,
            238,
            239,
            242,
            243,
            244,
            457,
            246,
            229,
            458,
            234,
            235,
            247,
            466,
            248,
        ]
    )
    order.extend(range(249, 274))

    def strip(d):
        block = [
            289,
            274,
            292,
            *range(276, 289),
            290,
            291,
            293,
            *range(295, 330),
            275,
            331,
            330,
            294,
            *range(332, 435),
            436,
            275,
            435,
            440,
            438,
            437,
            440,
            441,
            *range(442, 447),
        ]
        order.extend(j + d for j in block)

    assert len(order) == 276
    strip(0)
    assert len(order) == 450, len(order)
    order.extend(
        [
            *range(447, 457),
            459,
            464,
            460,
            461,
            462,
            465,
            463,
            *range(467, 477),
            478,
            477,
            457,
            480,
            458,
            479,
            466,
            *range(481, 502),
        ]
    )
    assert len(order) == 505, len(order)
    strip(228)
    order.extend(range(675, 763))
    assert len(order) == 767, len(order)
    out = [w[i] for i in order]
    dest = {
        4 * i: [
            (kind, "D_800A052C" if symbol == ".rodata" else symbol)
            for kind, symbol in refs[4 * j]
        ]
        for i, j in enumerate(order)
        if 4 * j in refs
    }

    def field(i, shift, reg):
        out[i] = (out[i] & ~(31 << shift)) | (reg << shift)

    def swap(i, first, second):
        a, b = [out[i] >> s & 31 for s in (first, second)]
        field(i, first, b)
        field(i, second, a)

    for i in (236, 242, 479):
        out[i] -= 88
    for i in (269, 278, 333, 337, 371, 405):
        out[i] -= 28
    for i in (455, 507, 562, 566, 600, 634):
        out[i] -= 12
    for i in (468, 472, 743):
        out[i] += 16
    for i, base in [(242, 10), (245, 11), (479, 13), (481, 14)]:
        field(i, 16 if i in (242, 479) else 11, base)
        j = 249 if i < 300 else 483
        field(j, 21 if i in (242, 479) else 16, base)
    for base in (0, 229):
        swap(290 + base, 11, 16)
        swap(294 + base, 11, 16)
        # Use likely branches to fill the skipped alpha store and merge the two advances.
        out[439 + base] += 16 << 26
        for i, delta in [(439, 4), (441, 2), (448, 271 - 449)]:
            j = i + base
            out[j] = (out[j] & ~65535) | (delta & 65535)
    for i in range(270, 747):
        x = out[i]
        op = x >> 26
        if 459 <= i <= 483:
            continue
        shifts = (
            [21, 16, 11]
            if op == 0
            else [16]
            if op == 17 and (x >> 21 & 31) in (0, 2, 4, 6)
            else []
            if op in (3, 17)
            else [21]
            if op in (49, 57)
            else [21, 16]
        )
        for s in shifts:
            reg = x >> s & 31
            if 10 <= reg <= 15 or 24 <= reg <= 25:
                regs = [10, 11, 12, 13, 14, 15, 24, 25]
                field(i, s, regs[(regs.index(reg) + 2) % 8])
    for base in (0, 229):
        for i in (270, 449):
            field(i + base, 16, 13 if not base else 24)
        field(271 + base, 11, 12 if not base else 15)
        field(273 + base, 21, 12 if not base else 15)
        field(273 + base, 16, 13 if not base else 24)
    for i in (264, 457, 497):
        out[i] += 1
    out[746] -= 1
    for i in (338, 567):
        out[i], out[i + 1], out[i + 3] = out[i + 1], out[i + 3], out[i]
    return out, dest


def guards(raw, refs):
    out, dest = schedule(raw, refs)
    w = struct.unpack(">763I", raw)
    rows = []

    def rel(tab, i):
        return ":".join(tab[4 * i][0]) if 4 * i in tab else "-"

    j = 0
    for i, x in enumerate(w):
        before = rel(refs, i)
        after = rel(dest, j)
        extra = ""
        if j + 1 in (242, 245, 438, 667):
            assert (j + 1) * 4 not in dest
            extra = f"0x{out[j + 1]:08X}"
        if x != out[j] or before != after or extra:
            rows.append(
                f"generated_F5800,func_150C8DB8,0x{i * 4:X},0x{x:08X},0x{out[j]:08X},{before},{after},Bind ring projection literals and normalize strip scheduling and temporary registers,{extra},{'-' if extra else ''},false"
            )
        j += 1 + bool(extra)
    assert j == 767
    return rows, out, dest


def replay(code, k, pool, coverage=None, capture=None):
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
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    for p, n in [(0, 0x200000), (0x15000000, 0x200000)]:
        u.mem_map(p, n)
    entry = 0x150C8DB8
    u.mem_write(entry, code)

    def w(p, f, *args):
        u.mem_write(p & 0x1FFFFFFF, struct.pack(">" + f, *args))
        if capture is not None:
            data = struct.pack("<" + f, *args)
            capture.extend(
                struct.pack("<II", p, len(data)) + data + bytes(-len(data) % 4)
            )

    def rd(p, n):
        return bytes(u.mem_read(p & 0x1FFFFFFF, n))

    def word(p):
        return int.from_bytes(rd(p, 4), "big")

    def reg(i):
        return u.reg_read(i) & 0xFFFFFFFF

    def ret(x):
        u.reg_write(r.UC_MIPS_REG_V0, x)

    obj = 0x24000
    dl = 0x30000
    count = [0, 1, 2, 3, 5, 8, 12, 16][k % 8]
    buf = k // 8 % 2
    profile = 0x800A0500
    w(profile, "28I", *struct.unpack(">28I", pool))
    w(0x80088820, "II", 5, profile)
    w(0x800BE9C0, "B", buf)
    w(0x80090E84, "I", 0x2A000)
    w(0x2A000, "I", k + 5)
    w(0x800A4B38, "II", 0x334, 0x18923)
    w(
        obj + 16,
        "3f",
        rng.choice([0, 3300, -3570, 450]),
        -9.5,
        rng.choice([-200, 15, 3400]),
    )
    w(obj + 36, "I", count)
    w(obj + 64, "ff", rng.choice([2, 5, 17]), rng.choice([30, 500, 3]))
    w(obj + 84, "II", 0x38000, 0x3A000)
    w(obj + 864, "I", 0x26000)
    for i in range(max(1, count)):
        w(0x26000 + 8 * i, "ff", rng.uniform(-1, 1), rng.uniform(-1, 1))
    u.mem_write(dl, b"\xaa" * 8192)
    u.mem_write(0x38000, b"\x5a" * 16384)
    capture = None
    events = []

    def hook(cpu, pc, size, data):
        a, b, c, e = [reg(r.UC_MIPS_REG_A0 + i) for i in range(4)]
        sp = reg(r.UC_MIPS_REG_SP)
        if pc == 0x150CCD90:
            events.append((pc, reg(r.UC_MIPS_REG_F12)))
            for p, value in zip((b, c, e), [5.75, 120.25, 254.0]):
                w(p, "f", value)
        elif pc == 0x1510D0EC:
            events.append((pc, a, c, e))
            w(b, "I", 2048)
            ret(0x43000)
        else:
            argc = {
                0x15142B7C: 3,
                0x15142C10: 6,
                0x15142CF0: 8,
                0x1513F4E4: 3,
                0x15142FBC: 4,
            }[pc]
            args = [a, b, c, e][:argc] + [word(sp + i * 4) for i in range(4, argc)]
            if pc != 0x15142B7C:
                p = args[-1]
                args[-1] = rd(p, 1)[0]
                w(p, "B", 0)
            events.append((pc, *args))
            ret(a + 8)

    for pc in (
        0x150CCD90,
        0x1510D0EC,
        0x15142B7C,
        0x15142C10,
        0x15142CF0,
        0x1513F4E4,
        0x15142FBC,
    ):
        w(pc, "II", 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - entry) // 4),
            begin=entry,
            end=entry + len(code) - 4,
        )
    for i, value in enumerate([dl, obj, 0x21000]):
        u.reg_write(r.UC_MIPS_REG_A0 + i, value)
    u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
    u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
    u.emu_start(entry, 0x15000040, count=60000)
    assert reg(r.UC_MIPS_REG_PC) == 0x15000040 and reg(r.UC_MIPS_REG_SP) == 0x180000
    assert reg(r.UC_MIPS_REG_V0) == dl + 8 * (5 + 21 + 9 * count)
    return events, rd(dl, 8192), rd(0x38000, 16384), rd(obj, 0x368)


def expected(slot, k, cases, pool):
    events, dl, verts, _ = replay(slot, k, pool, capture=cases)
    cases.extend(bytes(4))
    out = bytearray()
    for ev in events:
        out.extend(struct.pack("<" + "I" * len(ev), *ev))
    out.extend(
        struct.pack("<I", 0x30000 + 8 * (26 + 9 * [0, 1, 2, 3, 5, 8, 12, 16][k % 8]))
    )
    out.extend(struct.pack("<2048I", *struct.unpack(">2048I", dl)))
    for i in range(0, len(verts), 16):
        out.extend(
            struct.pack("<6H", *struct.unpack_from(">6H", verts, i))
            + verts[i + 12 : i + 16]
        )
    return out


def native(slot, body, pool):
    total = 128
    cases = bytearray(struct.pack("<I", total))
    want = [expected(slot, k, cases, pool) for k in range(total)]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "candidate.h").write_bytes(body.encode())
        (t / "cases.bin").write_bytes(cases)
        (t / "test.c").write_bytes(
            (Path(__file__).parent / "fixtures/ring_draw_150c8db8.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.arena=0x20000,--section-start=.globals=0x80080000",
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
            ("10894295.0f", "0.0f"),
            ("0x1daca0", "0x1daca1"),
            ("size + texture - 32", "size + texture - 16"),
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
        if line.startswith("../ido/") and line.endswith(" " + SOURCE)
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "ring.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(
            args[:-3] + ["-o", str(obj), str(src)],
            cwd=C,
            check=True,
            capture_output=True,
        )
        raw, refs = payload(obj, NAME)
        from tools.check_ring_updater_150c8a68_pool import verify

        verify(obj)
        data = obj.read_bytes()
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
        literals = Path(tmp + "/pool").read_bytes()
        start = data.index(literals)
        for index in range(len(literals)):
            bad = bytearray(data)
            bad[start + index] ^= 1
            obj.write_bytes(bad)
            try:
                verify(obj)
            except ValueError:
                continue
            raise AssertionError(index)
    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    symbols[".rodata"] = symbols["D_800A052C"]
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    pool_at = elf_slot_offset(elf, 0x800A052C, 68)
    assert literals == elf[pool_at : pool_at + 68] + bytes(12)
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        rows, adjusted, reloc = guards(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">767I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0xF6268:0xF6E64]
        assert struct.pack(">767I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">767I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class RingDraw(unittest.TestCase):
    def test_replay(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        elf = (C / "build/conker.us.elf").read_bytes()
        at = elf_slot_offset(elf, 0x800A0500, 112)
        pool = elf[at : at + 112]
        rom = ROM.read_bytes()
        slot = rom[0xF6268:0xF6E64]
        self.assertEqual(struct.unpack_from(">I", rom, 0x230964)[0], ENTRY)
        text = (C / SOURCE).read_text()
        start = text.rindex("typedef struct {", 0, text.index("} RingDraw150C8DB8;"))
        body = text[
            start : text.index("\n}", text.index("Gfx *func_150C8DB8(", start)) + 2
        ]
        code = compile_candidate(body)
        header = text[
            text.rindex(
                "typedef struct {", 0, text.index("} RingUpdate150C8A68;")
            ) : text.index("} RingUpdate150C8A68;") + len("} RingUpdate150C8A68;")
        ]
        native(slot, header + "\n" + body, pool)
        coverage = set()
        calls = 0
        for k in range(1024):
            a = replay(slot, k, pool, coverage)
            b = replay(code, k, pool)
            self.assertEqual(a, b, k)
            calls += len(a[0])
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">763I", code), struct.unpack(">767I", slot)
                )
            ),
            276,
        )
        self.assertEqual((calls, len(coverage)), (41344, 657))
