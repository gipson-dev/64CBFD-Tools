"""Verify sequence sound, music, animation and effect dispatch against retail."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15029BB8
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_50D80.c"
NAME = "func_15029BB8"


def guards(raw, refs):
    w = struct.unpack(">826I", raw)
    out = list(w)
    # Independent state writes and gain calculation before the sound callback.
    out[168:182] = [
        w[i]
        for i in (170, 173, 171, 172, 168, 169, 175, 176, 174, 177, 179, 180, 181, 178)
    ]

    def rename(lo, hi, mapping):
        for i in range(lo, hi + 1):
            op = w[i] >> 26
            for shift in (
                (21, 16, 11)
                if op == 0
                else () if op in (2, 3, 17, 49, 57) else (21, 16)
            ):
                reg = (w[i] >> shift) & 31
                out[i] += (mapping.get(reg, reg) - reg) << shift

    # Keep the clip ID and loop flag live across the initial animation call.
    rename(409, 473, {8: 9, 3: 8, 2: 3})
    out[410] = w[410]
    out[449], out[450] = out[450], out[449]
    # Palette address, mode, and index temporaries for the two fade paths.
    rename(503, 522, {13: 12, 25: 11, 3: 2, 11: 13, 2: 3, 12: 25})
    out[505] = w[505]
    rename(549, 564, {13: 15, 25: 11, 3: 2, 11: 13, 2: 3, 15: 25})
    rename(568, 569, {3: 2})
    out[567:572] = [out[i] for i in (568, 569, 571, 570, 567)]
    rename(575, 790, {24: 25, 25: 24})
    dest = refs.copy()
    dest[569 * 4] = dest.pop(571 * 4)
    rows = []
    for i, x in enumerate(w):
        if out[i] != x:
            rel = ":".join(refs[i * 4][0]) if i * 4 in refs else "-"
            after = ":".join(dest[i * 4][0]) if i * 4 in dest else "-"
            rows.append(
                f"generated_50D80,func_15029BB8,0x{i*4:X},0x{x:08X},0x{out[i]:08X},{rel},{after},Normalize sequence audio and effect register allocation and scheduling,,,false"
            )
    return rows, out, dest


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        source = (C / SOURCE).read_text()
        types = source[
            source.index("typedef struct {\n    u8 group;") : source.index(
                "extern s32 D_800C35B0"
            )
        ]
        types += source[
            source.index("typedef struct {\n    s8 tag;") : source.index(
                "extern SequenceSearchRecord50D80"
            )
        ]
        (t / "types.h").write_text(types)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/sequence_handler_15029bb8.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-fno-math-errno",
                "-Wa,-I," + tmp,
                str(t / "test.c"),
                "-o",
                str(t / "test"),
            ]
            subprocess.run(cmd, cwd=ROOT, check=True)
            got = subprocess.check_output([str(t / "test")])
            assert len(got) == len(want), (len(got), len(want))
            if got != want:
                raise AssertionError(
                    [(i, x, y) for i, (x, y) in enumerate(zip(got, want)) if x != y][
                        :12
                    ]
                )
            print(opt, len(got))
        for old, new in [
            ("0x7FFF", "0x6FFF"),
            ("0x800;", "0x801;"),
            ("2.0f *", "3.0f *"),
        ]:
            assert old in body
            (t / "candidate.h").write_text(body.replace(old, new))
            subprocess.run(cmd, cwd=ROOT, check=True)
            assert subprocess.check_output([str(t / "test")]) != want, old


def replay(slot, code, body, rom):
    from unicorn import (
        Uc,
        UC_MODE_MIPS32,
        UC_MODE_BIG_ENDIAN,
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
        mips_const as r,
    )
    import random

    pick = random.Random(ENTRY).choice
    helpers = {
        0x15023BB0: 11,
        0x15023DE0: 12,
        0x10003C40: 4,
        0x1000FA64: 12,
        0x1000E134: 1,
        0x1000D96C: 3,
        0x1000E588: 3,
        0x1000E46C: 4,
        0x1000DF68: 3,
        0x1000E654: 4,
        0x1000DE1C: 2,
        0x1505E650: 7,
        0x1517EE40: 6,
        0x1503DE70: 3,
        0x15060F28: 2,
        0x150F5420: 4,
        0x15178EFC: 1,
        0x151D66F0: 2,
        0x1518894C: 3,
        0x15188810: 3,
        0x15188AD0: 1,
        0x151557FC: 3,
        0x15155F90: 0,
    }

    def vm(binary):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x10000000, 0x20000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, binary)
        events = []
        seen = set()
        calls = set()

        def put(p, v):
            u.mem_write(p, struct.pack(">I", v))

        def hook(u, pc, n, user):
            nonlocal index
            if pc not in helpers:
                seen.add(pc)
                return
            calls.add(pc)
            args = [u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4)]
            args.extend(
                struct.unpack(">8I", u.mem_read(u.reg_read(r.UC_MIPS_REG_SP) + 16, 32))
            )
            args = args[: helpers[pc]]
            events.append(pc)
            result = 0
            if pc == 0x15023BB0:
                assert args[0] == 0x100000
                put(args[3], 0x101000 if config & (1 << index) else 0)
                result = (100, 40, 70)[index]
                index += 1
                args = args[1:3] + args[4:]
            elif pc == 0x15023DE0:
                assert args[2] == 0
                put(args[0], 0x101000 if config & 1 else 0)
                put(args[1], 0)
                put(args[3], 100)
                args = args[4:]
            elif pc == 0x10003C40:
                result = 0 if config & 8 else 0x130000
            elif pc == 0x1000E134:
                result = config & 16
            elif pc == 0x1505E650:
                put(args[0] + 0x2D0, 0x151000)
            events.extend(args)
            u.reg_write(r.UC_MIPS_REG_V0, result)

        for pc in helpers:
            u.mem_write(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(binary) - 1)
        u.mem_write(0x84110, bytes(i * 9 for i in range(24)))
        put(0xC35B8, 27)
        u.mem_write(0xC35EA, bytes([99]))
        u.mem_write(0xC3C8E, bytes([0, 10]))
        u.mem_write(0x140000, struct.pack(">3f", 11.75, -22.25, 340.875))
        u.mem_write(0x150018, struct.pack(">f", 45))
        u.mem_write(0x151018, struct.pack(">f", 90))
        index = 0

        def run():
            nonlocal index
            index = 0
            events.clear()
            u.mem_write(0x100000, struct.pack(">bBhbbh", *event))
            u.mem_write(0x101000, struct.pack(">bBhbbh", *other))
            u.mem_write(0x110004, bytes([75 if config & 32 else 1]))
            u.mem_write(0x110084, struct.pack(">h", event[2] if config & 64 else 12))
            put(0x1102D0, 0 if config & 128 else 0x150000)
            u.mem_write(0x130000, bytes([165]) * 16)
            u.mem_write(0xC3C8A, bytes([2]))
            u.mem_write(0xC3E78, bytes([3]))
            u.mem_write(
                0x180010,
                struct.pack(
                    ">6I",
                    2,
                    0 if config & 256 else 0x110000,
                    0x120000 if config & 512 else 0,
                    0x140000,
                    99,
                    seek,
                ),
            )
            for j, v in enumerate([0x100000, 3, 56, time]):
                u.reg_write(r.UC_MIPS_REG_A0 + j, v)
            u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
            u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
            u.reg_write(r.UC_MIPS_REG_S0, 0x12345678)
            u.emu_start(ENTRY, 0x15000040, count=1200)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
                and u.reg_read(r.UC_MIPS_REG_S0) == 0x12345678
            )
            assert u.mem_read(0x100000, 8) == struct.pack(">bBhbbh", *event)
            events.extend(
                [
                    u.reg_read(r.UC_MIPS_REG_V0),
                    u.mem_read(0xC3C8A, 1)[0],
                    u.mem_read(0xC3E78, 1)[0],
                ]
            )
            return tuple(events), bytes(u.mem_read(0x130000, 16))

        return run, seen, calls

    retail, coverage, calls = vm(slot)
    candidate, _, _ = vm(code)
    cases = []
    for tag, values, filters in [
        (6, [12], range(3)),
        (10, [22], range(2)),
        (8, [2], range(11)),
        (2, [4, -1], [0, 1]),
        (5, [1, 4, 92, 86, 118, 45, 87, 0], [0, 1, 2]),
        (-1, [5], [1]),
    ]:
        for value in values:
            for f in filters:
                for seek in range(2):
                    for j in range(16):
                        config = pick(range(1024)) if j > 3 else (0, 7, 3, 33)[j]
                        cases.append(
                            (
                                (
                                    tag,
                                    2,
                                    value,
                                    f,
                                    pick([0, 1, 2, 4]),
                                    pick([-1, 0, 1, 6, 256]),
                                ),
                                (
                                    tag,
                                    1,
                                    value,
                                    pick([0, 1, 2]),
                                    pick([0, 1]),
                                    pick([0, 1]),
                                ),
                                config,
                                seek,
                                pick([10, 20, 100, 110]),
                            )
                        )
    inputs = bytearray(struct.pack("<I", len(cases)))
    want = bytearray()
    for i, (event, other, config, seek, time) in enumerate(cases):
        expected = retail()
        assert expected == candidate(), i
        events, sound = expected
        assert events[-3] == (event[0] != -1)
        inputs += struct.pack("<bBhbbhbBhbbhIII", *event, *other, config, seek, time)
        want += struct.pack(f"<{len(events)}I", *events) + struct.pack(
            "<4B5H2B", *struct.unpack(">4B5H2B", sound)
        )
    print(len(cases), len(coverage), len(calls))
    assert len(coverage) >= 811 and calls == set(helpers)
    native(body, inputs, want)


def compile_candidate(body):
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    text = (C / SOURCE).read_text()
    assert text.count(body) == 1
    make = subprocess.check_output(
        ["make", "-n", "-W", SOURCE, "build/" + SOURCE + ".o"], cwd=C, text=True
    )
    (args,) = [
        shlex.split(line)
        for line in make.splitlines()
        if line.startswith("../ido/")
        and line.endswith(" " + SOURCE)
        and "nounroll" not in line
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "sequence.c"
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
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    rows, adjusted, reloc = guards(raw, refs)

    ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
    assert [line for line in ledger if f",{NAME}," in line] == rows
    adjusted = bound_blob(
        struct.pack(">826I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x57068:0x57D50]
    assert struct.pack(">826I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">826I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class SequenceHandler(unittest.TestCase):
    def test_sequence(self):
        rom = ROM.read_bytes()
        slot = rom[0x57068:0x57D50]
        for pos in (0x57EF8, 0x57F84):
            self.assertEqual(rom[pos : pos + 8], bytes.fromhex("0d40a6eeafaa0020"))
        self.assertEqual(rom[0x57EE8:0x57EEC], bytes.fromhex("afa00024"))
        self.assertEqual(rom[0x57F5C:0x57F64], bytes.fromhex("240c0001afac0024"))
        text = (C / SOURCE).read_text()
        start = text.index("extern u8 D_80084110")
        body = text[start : text.index("\n}", start) + 2]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">826I", code), struct.unpack(">826I", slot)
                )
            ),
            739,
        )
        replay(slot, code, body, rom)
