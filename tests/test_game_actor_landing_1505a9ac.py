"""Verify actor landing, fall damage and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x1505A9AC
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game_83300.c"
NAME = "func_1505A9AC"


def guards(raw, refs):
    w = struct.unpack(">786I", raw)
    out = list(w)
    # IDO interleaves the opening clearance store with a constant load.
    out[26], out[27], out[29] = w[29], w[26], w[27]
    # Swap the surface distance and descent limit FP temporaries.
    for i, shift in [
        (31, 6),
        (32, 11),
        (43, 11),
        (45, 11),
        (48, 11),
        (53, 11),
        (64, 16),
    ]:
        assert w[i] >> shift & 31 in (2, 12)
        out[i] ^= 14 << shift
    # Heading delta and frame counter occupy the opposite v registers.
    for i, shift in [
        (403, 16),
        (405, 21),
        (415, 16),
        (419, 11),
        (420, 16),
        (424, 11),
        (425, 11),
        (426, 21),
        (427, 11),
        (428, 21),
        (429, 21),
        (740, 16),
        (745, 16),
        (747, 21),
        (749, 21),
    ]:
        assert w[i] >> shift & 31 in (2, 3)
        out[i] ^= 1 << shift
    # Retail clears the flags before branching. Both paths preload 20.0f.
    assert w[753] >> 16 == 0x1000 and w[754] >> 16 == 0xA20F
    assert w[760] == 0x3C0141A0
    out[753:755] = [w[754], w[753] + 1, w[760]]
    for i in (34, 41, 83, 100, 115, 121, 168, 172, 386, 390, 398):
        assert i + 1 + (w[i] & 65535) in (756, 781, 782)
        out[i] += 1
    assert max(refs) < 753 * 4
    rows = []
    for i, x in enumerate(w[:755]):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        extra = "0x3C0141A0" if i == 754 else ""
        if x != out[i] or extra:
            rows.append(
                f'game_83300,func_1505A9AC,0x{i*4:X},0x{x:08X},0x{out[i]:08X},{before},{before},Normalize landing temporaries and preload the clearance limit in the branch delay,{extra},{"-" if extra else ""},false'
            )
    return rows, out, refs


def little_endian(data):
    # Only these actor members are wider than a byte in the fixture.
    data = bytearray(data)
    for k in (
        0x18,
        0x20,
        0x24,
        0x28,
        0x3C,
        0x44,
        0xF4,
        0x118,
        0x164,
        0x168,
        0x184,
        0x1CC,
    ):
        data[k : k + 4] = data[k : k + 4][::-1]
    for k in (0x76, 0x7A, 0x84):
        data[k : k + 2] = data[k : k + 2][::-1]
    assert data[0x31C:0x320] == struct.pack(">I", 0x120000)
    data[0x31C:0x320] = bytes(4)
    return data


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/actor_landing_1505a9ac.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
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
            ("600.0f", "650.0f"),
            ("0x19D", "0x19C"),
            ("0x13) & 0x1F", "0x113) & 0x1F"),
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

    RNG = random.Random(0x1505A9AC)
    pick = RNG.choice
    start = 0x1505A9AC
    helpers = {
        0x1513783C: 3,
        0x1507CD64: 2,
        0x15055C88: 1,
        0x15060B70: 2,
        0x1505E650: 7,
        0x15174690: 9,
        0x15060A9C: 2,
    }

    def vm(code):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(start, code)
        u.mem_write(0x994E8, rom[0x23DFA8:0x23DFCC])
        events = []
        covered = set()

        def hook(u, pc, n, data):
            if pc in helpers:
                args = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4)]
                args.extend(
                    struct.unpack(
                        ">5I", u.mem_read(u.reg_read(r.UC_MIPS_REG_SP) + 16, 20)
                    )
                )
                events.append((hex(pc), args[: helpers[pc]]))
            else:
                covered.add(pc)

        for pc in helpers:
            u.mem_write(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=start, end=start + len(code) - 1)

        def run(actor, s, other, level, player, mode, floor):
            events.clear()
            for p, b in [
                (0x110000, actor),
                (0x120000, s),
                (0xCC2D0, other),
                (0xBE9F0, struct.pack(">I", level)),
                (0xC3E78, bytes([player])),
                (0xCC27C, bytes([mode])),
            ]:
                u.mem_write(p, bytes(b))
            for reg, val in [
                (r.UC_MIPS_REG_A0, 0x110000),
                (r.UC_MIPS_REG_A1, struct.unpack(">I", struct.pack(">f", floor))[0]),
                (r.UC_MIPS_REG_SP, 0x180000),
                (r.UC_MIPS_REG_RA, 0x15000040),
                (r.UC_MIPS_REG_S0, 0x123456),
            ]:
                u.reg_write(reg, val)
            u.emu_start(start, 0x15000040, count=3000)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
                and u.reg_read(r.UC_MIPS_REG_S0) == 0x123456
            )
            return list(events), u.mem_read(0x110000, len(actor)) + u.mem_read(
                0x120000, len(s)
            ) + u.mem_read(0xCC2D0, len(other))

        return run, covered

    a, c = vm(slot)
    b, _ = vm(code)
    count = 0
    inputs = bytearray(struct.pack("<I", 2048))
    want = bytearray()
    for i in range(16384):
        actor = bytearray(0x32C)
        s = bytearray(0x140)
        other = bytearray(0x32C)

        def put(k, v, t="f"):
            struct.pack_into(">" + t, actor, k, v)

        floor = pick([0, 50, -90])
        y = floor + pick([-1, -3, -15, -10, -5, 0, 0.5, 1, 40, -100])
        put(0x31C, 0x120000, "I")
        put(0x18, y)
        put(0x20, pick([-80, -45, -25, -15, -8, 0, 14, 27]))
        put(0x28, pick([0, 0.5, 1, 10, 45]))
        put(0x3C, pick([0, 7, 13, 22]))
        put(0x118, y + pick([-60, 40, 20]))
        put(0x1CC, y + pick([0, 0, 0, 10, 600, 601, 1200, 1900, 91000]))
        put(0x184, pick([0, 0x1000, 0x2000, 0x113, 0x13, 14, RNG.randrange(32)]), "I")
        put(4, pick([0x75, 2]), "B")
        put(0x84, pick([0, 0, 0x3B, 0x3C]), "H")
        for k in [0x76, 0x7A, 0x100, 0xF7]:
            actor[k] = RNG.randrange(256)
        for k in [0x65, 0x104, 0xAD, 0x109, 0x110, 0x7F, 0xA8]:
            actor[k] = int(RNG.randrange(10) == 0)
        actor[0x1CA] = pick([0, 1, 2, 5])
        actor[0x274] = pick([0, 1])
        actor[0xA9] = pick([0, 0, 0, 2])
        other[0x24C] = pick([0, 1])
        s[0x4F] = int(i % 10 == 0)
        s[0x4E] = pick([0, 0, 1])
        s[0x78] = pick([0, 1, 0x21, 0x25, 3])
        args = (
            actor,
            s,
            other,
            pick([0x14, 0x43, 0x29, 0]),
            pick([0, 5]),
            pick([0, 1]),
            floor,
        )
        m, n = a(*args)
        p, q = b(*args)
        assert m == p and n == q, (
            i,
            m,
            p,
            [(hex(j), v, w) for j, (v, w) in enumerate(zip(n, q)) if v != w][:12],
        )
        count += len(m)
        if i < 2048:
            inputs += little_endian(actor + s + other) + struct.pack("<IBBf", *args[3:])
            want += little_endian(n)
            for pc, values in m:
                # Normalize the actor pointer after checking its exact position.
                pc = int(pc, 16)
                if pc != 0x15174690:
                    assert (
                        values.pop(1 if pc in (0x15060B70, 0x15060A9C) else 0)
                        == 0x110000
                    )
                want += struct.pack("<I" + "I" * len(values), pc, *values)
    assert (count, len(c)) == (10516, 777)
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
        if line.startswith("../ido/") and line.endswith(" build/" + SOURCE)
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "landing.c"
        obj = src.with_suffix(".o")
        src.write_bytes(
            subprocess.check_output(
                [
                    "python3",
                    "../tools/asm-processor/asm_processor.py",
                    "-O2",
                    "-g3",
                    SOURCE,
                ],
                cwd=C,
            )
        )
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
        struct.pack(">787I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x87E5C:0x88AA8]
    assert struct.pack(">787I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">787I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class ActorLanding(unittest.TestCase):
    def test_landing(self):
        rom = ROM.read_bytes()
        slot = rom[0x87E5C:0x88AA8]
        self.assertEqual(rom[0x7DAE8:0x7DAF0], bytes.fromhex("0d416a6b8e050180"))
        text = (C / SOURCE).read_text()
        start = text.index("void func_1505A9AC(struct127 *actor, f32 floorY) {")
        body = text[start : text.index("\n}", start) + 2]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">786I", code), struct.unpack(">787I", slot)
                )
            ),
            717,
        )
        replay(slot, code, body, rom)
