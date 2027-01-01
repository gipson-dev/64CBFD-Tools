"""Verify the scene loader, relocation guards and native vertex buffers."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x150039E0
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game_30E90.c"
NAME = "func_150039E0"


import hashlib
import random


def scene_schedule(raw, refs):
    """Derive retail scheduling from the compiled loader alone."""
    import struct

    words = list(struct.unpack(">741I", raw))
    out = words.copy()
    dest = refs.copy()

    def fields(x, roles):
        op = x >> 26
        if op in (2, 3):
            return x
        shifts = {0: (21, 16, 11), 1: (21,), 17: (16,), 49: (21,), 57: (21,)}.get(
            op, (21, 16)
        )
        for shift in shifts:
            reg = (x >> shift) & 31
            x += (roles.get(reg, reg) - reg) << shift
        return x

    def rename(start, end, roles):
        for i in range(start, end):
            out[i] = fields(out[i], roles)

    def perm(start, end, indices):
        assert len(indices) == end - start
        out[start:end] = [words[i] for i in indices]
        for i in range(start, end):
            dest.pop(i * 4, None)
        for i, j in enumerate(indices, start):
            if j * 4 in refs:
                dest[i * 4] = refs[j * 4]

    def swap(i):
        x = out[i]
        assert x >> 26 in (20, 21) or (x >> 26 == 0 and x & 63 == 33)
        diff = ((x >> 21) ^ (x >> 16)) & 31
        out[i] ^= (diff << 21) | (diff << 16)

    def move_reg(dst, src):
        return src << 21 | dst << 11 | 37

    def retarget(i, j):
        assert out[i] >> 26 in (4, 5)
        out[i] = (out[i] & ~65535) | ((j - i - 1) & 65535)

    temps = [10, 11, 12, 13, 14, 15, 24, 25]
    prev = dict(zip(temps, temps[-1:] + temps[:-1]))
    nxt = dict(zip(temps, temps[1:] + temps[:1]))
    # Interleave count loads and division, then schedule the loop head.
    perm(35, 37, [36, 35])
    perm(89, 91, [90, 89])
    perm(100, 104, [103, 101, 102, 100])
    rename(100, 101, {3: 2})
    rename(110, 111, {24: 3})
    rename(111, 112, {3: 2})
    swap(111)
    rename(113, 114, {24: 3})
    swap(113)
    # Materialize the bounds argument separately from the placement cursor.
    assert words[113] & 63 == 33 and words[141] >> 26 == 43
    perm(114, 116, [114, 113])
    out[115] = fields(out[115], {24: 3, 8: 14})
    rename(114, 115, prev)
    rename(116, 134, prev)
    # The bounds spill now precedes the matching scale and command copies.
    assert words[141] & 65535 == 104
    out[141] = fields(out[141], {8: 14})
    rename(157, 159, {2: 3})
    # Keep the raw callback in v1. Delay address formation until after the
    # transform test, using a shared stride for the three action lookups.
    perm(
        159,
        191,
        [
            159,
            159,
            160,
            161,
            160,
            163,
            164,
            165,
            *range(166, 172),
            172,
            115,
            162,
            177,
            174,
            175,
            176,
            178,
            179,
            180,
            *range(182, 188),
            188,
            190,
        ],
    )
    retarget(159, 199)
    out[160] = move_reg(2, 3)
    retarget(162, 167)
    # (index * 4 - index) * 4 becomes a single unsigned multiply.
    for j, k in [(172, 173), (180, 182), (188, 189)]:
        shift, sub, scale = words[j : j + 3]
        idx = (shift >> 16) & 31
        tmp = (shift >> 11) & 31
        assert shift == idx << 16 | tmp << 11 | 2 << 6
        assert sub == tmp << 21 | idx << 16 | tmp << 11 | 35
        assert scale == tmp << 16 | tmp << 11 | 2 << 6
        stride = ((1 << ((shift >> 6) & 31)) - 1) << ((scale >> 6) & 31)
        out[163] = 9 << 26 | 4 << 16 | stride
        out[k] = idx << 21 | 4 << 16 | 25
        out[177 if k == 173 else k + 1] = tmp << 11 | 18
    assert out[165] >> 26 == 21 and words[165] == words[172]
    out[165] = (out[165] & 0x03FFFFFF) | (5 << 26)
    retarget(165, 173)
    out[166] = 0
    rename(199, 200, {2: 3})
    # Reuse the saved converted zero for all three halfword stores.
    assert words[205] >> 26 == 33 and (words[205] & 65535) == (words[204] & 65535)
    perm(201, 211, [201, 229, 210, 204, 208, 209, 202, 203, 206, 207])
    for i in (196, 201, 204):
        rename(i, i + 1, {12: 2})
    rename(202, 203, {24: 12})
    rename(203, 204, {2: 3})
    rename(207, 208, {3: 2})
    rename(222, 226, {3: 2})
    # Both zero-valued floating temporaries are live at these stores.
    for i, j in [(217, 219), (219, 217)]:
        assert words[i] >> 26 == 57
        out[i] = (words[i] & ~(31 << 16)) | (words[j] & (31 << 16))
    perm(229, 238, [231, 232, 230, 233, 234, 235, 236, 237, 234])
    rename(229, 230, {2: 3})
    retarget(229, 391)
    rename(230, 231, {24: 12})
    rename(233, 234, {9: 5})
    rename(234, 235, {5: 6})
    retarget(236, 262)
    out[237] = move_reg(9, 5)
    rename(238, 305, prev)
    rename(247, 248, {9: 5})
    swap(244)
    swap(247)
    rename(266, 267, {6: 5})
    rename(305, 306, {24: 15, 3: 10})
    rename(306, 307, {3: 10})
    rename(308, 309, {25: 24})
    # Resident geometry path and independent source loads.
    for i in (394, 397):
        rename(i, i + 1, {2: 3})
    swap(404)
    perm(406, 408, [407, 406])
    rename(406, 408, {12: 13, 13: 12})
    perm(429, 432, [431, 429, 430])
    rename(84, 532, {23: 30, 30: 23})
    rename(504, 509, {2: 13})
    # The explicit transform test restores the retail temporary order after
    # the branch. Only the later reload at word 627 still needs rotation.
    rename(510, 548, nxt)
    rename(627, 628, nxt)
    swap(538)
    # The asset base remains in the same stack slot on both layouts.
    for i in range(84, 532):
        x = out[i]
        if x >> 26 in (35, 43) and x >> 21 & 31 == 29:
            off = x & 65535
            out[i] = x - off + {88: 96, 116: 128, 72: 84, 104: 76, 84: 92}.get(off, off)
    rows = []
    for i, (x, y) in enumerate(zip(words, out)):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * i][0]) if 4 * i in dest else "-"
        if x != y or before != after:
            note = "Normalize scene loader registers and instruction scheduling"
            if 159 <= i <= 190:
                note = "Schedule action lookup with shared 12-byte multiplier instead of shifts"
            elif 201 <= i <= 210:
                note = "Reuse the converted zero across three delta stores"
            elif 229 <= i <= 237:
                note = "Schedule model comparison and keep a copy of the model index"
            elif i in (114, 115, 141, 502):
                note = "Rematerialize and spill placement pointer for the bounds call"
            rows.append(
                f"game_30E90,func_150039E0,0x{i * 4:X},0x{x:08X},0x{y:08X},{before},{after},{note},,,false"
            )
    return rows, out, dest


def replay(rom, code, k, poison=0, coverage=None, seed=0, cases=None):
    from unicorn import (
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
        UC_MODE_BIG_ENDIAN,
        UC_MODE_MIPS32,
        Uc,
    )
    from unicorn.mips_const import (
        UC_MIPS_REG_A0,
        UC_MIPS_REG_PC,
        UC_MIPS_REG_RA,
        UC_MIPS_REG_SP,
        UC_MIPS_REG_V0,
    )

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_map(0x15000000, 0x200000)
    entry = 0x150039E0
    stop = 0x15000100
    put = u.mem_write

    def pack(p, f, *a):
        put(p, struct.pack(">" + f, *a))

    def read(p, size=4):
        return int.from_bytes(u.mem_read(p, size), "big")

    put(entry, code)
    put(0x15004AAC, rom[0x31F5C:0x32200])
    put(0x28000, bytes.fromhex("df00000000000000"))
    rng = random.Random(k)
    mode = k % 16
    primary = 0x20000
    supplement = 0x22000
    counts = [(0, 0), (2, 1), (0, 3), (4, 0), (2, 4), (4, 2), (1, 0), (1, 0), (3, 5)]
    n, m = counts[min(mode, len(counts) - 1)]
    pack(0xB0E50, "I", 0x23000)
    put(0x17F000, bytes([poison]) * 0x1000)
    if poison:
        put(0x17FFE0, struct.pack(">I", seed))
    put(0xBE2A0, b"\x12" * 6)
    put(0xDBED0, b"\x99" * 204)
    events = []
    for i in range(67):
        pack(
            0x88C90 + i * 12,
            "III",
            0 if i in (0, 22) else 0x15040000 + i * 4,
            0x15050000 + i * 4,
            i + 260,
        )

    def make_asset(addr, num):
        size = (num % 4) * 16
        pack(addr, "5I", addr + 40 + size, 0, addr + 40 + size + 24, 0, num + 321)
        put(addr + 40, bytes((i + num) & 255 for i in range(size)))
        put(addr + 40 + size, bytes.fromhex("dc00000e00000018df00000000000000"))

    for i in [0, 1, 2, 113]:
        pack(0x23000 + i * 8, "I", 0x40000 + i * 256)
        make_asset(0x40000 + i * 256, i)
        pack(0xA26C0 + i * 12, "BBhhHBBH", 31, 45, -2, 33, 1500, 94, 8 + (i % 2), 1030)
    for j in range(n + m):
        p = (primary + j * 68) if j < n else (supplement + (j - n) * 68)
        kind = 0 if j >= n else rng.choice([0, 1, 2, 0x28000])
        if mode in (3, 5):
            kind = 1 if j < n else 0
        if mode in (4, 8):
            kind = 0
        if mode in (6, 7):
            kind = mode - 5
        model = rng.choice([0, 1, 2, 113])
        if mode in (2, 3, 4, 5):
            model = 113
        action = rng.choice([0, 22, 40, 66, 4, 0x15001000, 65535])
        pack(
            p,
            "6h5I3f",
            -5,
            1,
            j,
            10,
            -55,
            j + 100,
            kind,
            model,
            action,
            12345 + j,
            0,
            1.0,
            2.5,
            0.5,
        )
        pack(
            p + 44,
            "BBHHBBB",
            j + 1,
            j + 2,
            2,
            4,
            9,
            rng.choice([0, 21]),
            rng.randrange(2),
        )
        pack(p + 56, "IBBHH", 25, 8 + rng.randrange(2), 0, 2, 11)
    if cases is not None:
        cases.extend(struct.pack("<II", n, m))
        for j in range(n + m):
            addr = primary + j * 68 if j < n else supplement + (j - n) * 68
            cases.extend(swap(u.mem_read(addr, 68), "6h5I3f2B2H6BI2B3H"))

    cursor = 0x60000
    numassets = 0

    def hook(cpu, pc, nbytes, data):
        nonlocal cursor, numassets
        a, b, c, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        sp = cpu.reg_read(UC_MIPS_REG_SP)
        f, g = read(sp + 16), read(sp + 20)
        val = 0
        if pc == 0x1502B7F0:
            events.append((pc, b, c, e, f if b == 3 else 0))
            pack(a, "I", primary if b == 2 else supplement)
            val = (n if b == 2 else m) * 68
        elif pc == 0x10003C40:
            events.append((pc, a, b, c, e))
            if mode != 1:
                val = cursor
                cursor += ((a + 15) // 16 + 1) * 16
        elif pc == 0x1502B6BC:
            events.append((pc, b, c, e, f, g))
            val = 0x30000 + numassets * 256
            numassets += 1
            make_asset(val, g)
            pack(a, "I", 128)
        elif pc == 0x15004BF0:
            events.append((pc, a))
            val = 100 + len(events)
        elif pc == 0x15004AAC:
            events.append((pc, a, b))
        elif pc == 0x1510CE60:
            events.append((pc, a, b, c, e, f))
        elif pc == 0x15004CE0:
            events.append((pc, a, b))
        else:
            raise ValueError(hex(pc))
        cpu.reg_write(UC_MIPS_REG_V0, val)

    for pc in (
        0x1502B7F0,
        0x10003C40,
        0x1502B6BC,
        0x15004BF0,
        0x15004AAC,
        0x1510CE60,
        0x15004CE0,
    ):
        if cases is not None or not 0x15004AAC <= pc <= 0x15004CE0:
            put(pc, bytes.fromhex("03e0000800000000"))
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - entry) // 4),
            begin=entry,
            end=entry + len(code) - 4,
        )
    u.reg_write(UC_MIPS_REG_A0, k % 32)
    u.reg_write(UC_MIPS_REG_A0 + 1, 1)
    u.reg_write(UC_MIPS_REG_RA, stop)
    u.reg_write(UC_MIPS_REG_SP, 0x180000)
    u.emu_start(entry, stop, count=50000)
    assert (
        u.reg_read(UC_MIPS_REG_PC) == stop and u.reg_read(UC_MIPS_REG_SP) == 0x180000
    ), k
    return (
        events,
        bytes(u.mem_read(0xDBED0, 204)),
        bytes(u.mem_read(0xBE2A0, 6)),
        bytes(u.mem_read(0x60000, cursor - 0x60000)),
        bytes(u.mem_read(0x30000, 0x18000)),
    )


def swap(data, fmt):
    return struct.pack("<" + fmt, *struct.unpack(">" + fmt, data))


def expected(rom, slot, k, cases):
    ev, gl, counters, mem, _ = replay(rom, slot, k, cases=cases)
    vals = [x for row in ev for x in row]

    def value(off, n=4):
        return int.from_bytes(gl[off : off + n], "big")

    vals += [value(i) for i in [0, 4, 8, 12, 16, 20, 32, 36, 40, 44]] + [
        value(48, 1),
        value(184, 1),
        value(196),
        value(200),
    ]
    vals.extend(struct.unpack(">3H", counters))
    data = bytearray(struct.pack(f"<{len(vals)}I", *vals))
    for j in range(value(32)):
        data.extend(swap(mem[j * 160 : j * 160 + 160], "4I4H13I4B8H3IH6B2H4IH6BH2B3I"))
    data.extend(mem[value(32) * 160 :])
    return struct.pack("<I", len(data) // 4 + 1) + data


def native(rom, slot, body):
    total = 512
    cases = bytearray(struct.pack("<I", total))
    want = [expected(rom, slot, k, cases) for k in range(total)]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "candidate.h").write_bytes(body.encode())
        (t / "cases.bin").write_bytes(cases)
        (t / "test.c").write_bytes(
            (Path(__file__).parent / "fixtures/scene_loader_150039e0.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.arena=0x20000",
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
            ("record->mode = 4;", "record->mode = 3;"),
            (
                "record->other[j] = record->original[j];",
                "record->other[j] = record->original[0];",
            ),
            ("func_15004BF0(0);", "func_15004BF0(1);"),
            ("((record->transform & 1) == 1) != 0", "((record->transform & 1) == 1) == 0"),
            ("forceTransform = 1;", "forceTransform = 0;"),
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
        if line.startswith("../ido/") and ".compact" in line
    ]
    assert (
        args[-3] == "-o" and "-O2" in args and "-g3" in args and "-Wo,-noheurAB" in args
    )
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "scene.c"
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

        rows, adjusted, reloc = scene_schedule(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">741I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x30E90:0x31A24]
        assert struct.pack(">741I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">741I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class SceneLoader(unittest.TestCase):
    def test_scene_loader(self):
        rom = ROM.read_bytes()
        slot = rom[0x30E90:0x31A24]
        self.assertEqual(
            struct.unpack_from(">I", rom, 0x352D4)[0],
            0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF),
        )
        text = (C / SOURCE).read_text()
        start = text.index("typedef struct {\n    s16 rotation[3], position[3];")
        body = text[
            start : text.index("#undef SCENE_RECORDS", start)
            + len("#undef SCENE_RECORDS")
        ]
        code = compile_candidate(body)
        gold = struct.unpack(">741I", slot)
        coverage = set()
        words = struct.unpack(">741I", code)
        assert words[0] & 65535 == 65536 - 184 and 0x8FB60098 in words
        calls = 0
        changes = 0
        first = {}
        for k in range(1024):
            seed = [0x123450, 0, 0x40210, 0x80000100][k // 256]
            poison = 0xA5 if seed else 0
            a = replay(rom, slot, k % 256, poison, coverage=coverage, seed=seed)
            b = replay(rom, code, k % 256, poison, seed=seed)
            assert a == b, k
            h = hashlib.sha256(a[4]).hexdigest()
            if k < 256:
                first[k] = h
            elif first[k % 256] != h:
                changes += 1
            calls += len(a[0])

        self.assertEqual(sum(x == y for x, y in zip(words, gold)), 580)
        self.assertEqual((calls, len(coverage), changes), (35124, 732, 408))
        native(rom, slot, body)
