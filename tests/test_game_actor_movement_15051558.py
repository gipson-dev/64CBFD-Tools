"""Verify the actor movement, relocation guards and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15051558
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game_77AD0.c"
NAME = "func_15051558"


import hashlib
import random


def motion_schedule(raw, refs):
    """Apply register allocation and delay-slot changes to the actual IDO words."""
    import struct

    words = list(struct.unpack(">749I", raw))
    out = words.copy()
    dest = refs.copy()

    def perm(start, end, indices):
        assert len(indices) == end - start
        out[start:end] = [words[i] for i in indices]
        for i in range(start, end):
            dest.pop(i * 4, None)
        for i, j in enumerate(indices, start):
            if j * 4 in refs:
                dest[i * 4] = refs[j * 4]

    def rename(i, shifts, roles):
        for shift in shifts:
            reg = out[i] >> shift & 31
            out[i] += (roles.get(reg, reg) - reg) << shift

    def fp(start, end, roles):
        for i in range(start, end):
            op = out[i] >> 26
            if op in (49, 57):
                rename(i, [16], roles)
            if op == 17:
                fmt = out[i] >> 21 & 31
                if fmt in (0, 4):
                    rename(i, [11], roles)
                if fmt in (16, 20):
                    fun = out[i] & 63
                    rename(i, [11], roles)
                    if fun < 4 or fun >= 48:
                        rename(i, [16], roles)
                    if fun < 48:
                        rename(i, [6], roles)

    def cycle(start, end, offset):
        regs = [9, 10, 11, 12, 13, 14, 15, 24, 25]
        roles = dict(zip(regs, regs[offset:] + regs[:offset]))
        for i in range(start, end):
            op = out[i] >> 26
            if op in (2, 3):
                continue
            if op == 17:
                if out[i] >> 21 & 31 in (0, 4):
                    rename(i, [16], roles)
            elif op in (49, 57, 1):
                rename(i, [21], roles)
            else:
                rename(i, [21, 16, 11] if op == 0 else [21, 16], roles)

    # Initialize the trigger flag before spilling the second component.
    out[11], out[14] = words[14], words[11]
    assert words[239] >> 26 == 4
    rename(239, [21, 16], {2: 15, 15: 2})
    # IDO materializes the latch-release comparison as an XOR. The extra
    # temporary puts the following register cycle in retail order.
    cycle(257, 260, 1)
    assert words[260] == 0x3B190003 and words[261] == 0x5720000B
    out[260] = 0x24010003  # li at, 3
    out[261] = 0x57210000 | (words[261] & 0xffff)  # bnel t9, at, same target
    # Schedule the vertical speed clamp independently of the steering term.
    perm(604, 614, [605, 604, 608, 606, 607, 609, 611, 613, 612, 610])
    fp(635, 645, {10: 6, 4: 10, 6: 4})
    cycle(621, 686, 2)
    for i in (666, 668):
        assert out[i] & 65535 == 72
        out[i] += 12
    # Entry f12 is still zero on the water path. Use it for both arguments,
    # allowing the roll load to occupy the land exit delay slot.
    assert words[2] == words[725] == words[729] == words[734]
    assert words[738] >> 26 == 49 and words[737] & 63 == 6
    perm(
        691,
        738,
        [
            692,
            691,
            738,
            *range(693, 705),
            737,
            *range(705, 725),
            723,
            726,
            727,
            728,
            727,
            *range(730, 734),
            736,
            735,
        ],
    )
    cycle(707, 708, 2)
    cycle(737, 738, 2)
    for i in (20,):
        assert out[i] >> 26 in (4, 5)
        out[i] += 1
    for i in (726, 730):
        assert out[i] >> 16 == 0x4502 and i + 1 + (out[i] & 65535) == 737
        out[i] -= (2 << 16) + 1
    rows = []
    for i, (x, y) in enumerate(zip(words, out)):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * i][0]) if 4 * i in dest else "-"
        if x != y or before != after:
            note = "Normalize movement and tilt register allocation and instruction scheduling"
            if i >= 691:
                note = "Schedule water tilt and reuse incoming zero across branch delay slots"
            rows.append(
                f"game_77AD0,func_15051558,0x{i * 4:X},0x{x:08X},0x{y:08X},{before},{after},{note},,,false"
            )
    return rows, out, dict(sorted(dest.items()))


def replay(rom, elf, code, k, coverage=None, capture=None):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    from unicorn import (
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
        UC_MODE_BIG_ENDIAN,
        UC_MODE_MIPS32,
        Uc,
    )
    from unicorn import mips_const as reg

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x15000000, 0x200000)
    put = u.mem_write

    def pack(p, f, *a):
        put(p, struct.pack(">" + f, *a))

    def read(p):
        return int.from_bytes(u.mem_read(p, 4), "big")

    def r(n):
        return u.reg_read(n) & 0xFFFFFFFF

    entry = ENTRY
    stop = 0x15000040
    actor = 0x20000
    state = 0x24000
    put(entry, code)
    for addr, n in [(0x800A2D9C, 1), (0x80099304, 11), (0x800990C0, 16)]:
        off = elf_slot_offset(elf, addr, 4 * n)
        put(addr & 0x1FFFFFFF, elf[off : off + 4 * n])
    rng = random.Random(k)
    pick = rng.choice
    mode = k % 16
    linked = pick([0, 1, 2])
    for i, v in [
        (0x14, 11),
        (0x18, 4),
        (0x1C, -32),
        (0x20, pick([-36, -30, -2, 5])),
        (0x28, pick([-2, 0, 0, 1, 4, 5, 82])),
        (0x2C, 9),
        (0x30, 2),
        (0x34, -28),
        (0x3C, pick([0, 1, 2, 8, 13, 40])),
        (0x44, pick([8, 10])),
        (0x54, 1.25),
        (0xB8, pick([0, 7, -39])),
        (0xC4, pick([0, -10, 20, 42, -75, 92])),
        (0x118, pick([28, 60, 300])),
        (0x164, 5),
        (0x168, -12),
        (0x16C, 6),
        (0x170, -7),
    ]:
        pack(actor + i, "f", v)
    for i, v in [
        (0x83, pick([0, 0, 2, 3, 251])),
        (0x89, pick([0, 0, 0, 0, 254, 255])),
        (0x8A, 7),
        (0xAD, int(mode == 0)),
        (0x100, 3),
        (0x104, int(k % 13 == 0)),
        (0x110, pick([0, 0, 0, 1, 2, 3])),
        (0x13C, int(k % 17 == 0)),
        (0x162, pick([0, 1])),
        (0x1CA, int(k % 5 != 0)),
        (0x274, linked),
    ]:
        pack(actor + i, "B", v)
    for i, v in [
        (0x76, 138),
        (0x7A, pick([0, 0x8000])),
        (0x84, pick([0x28E, 0x101, 0xD0, 0])),
        (0x112, 0x5000),
    ]:
        pack(actor + i, "H", v)
    pack(actor + 0x184, "II", pick([0, 3, 4]) << 12, 0x36000)
    pack(actor + 0x31C, "I", state)
    pack(state, "fI", 12.5, k % 3 == 0)
    for i, v in [
        (0x17, k % 3 != 0),
        (0x44, pick([-1, 0, 7])),
        (0x4E, [0, 2, 2, 2, 1, 0, 0, 0, 0, 0, 2, 3, 0, 1, 2, 0][mode]),
        (0x4F, k % 7 == 0),
        (0x84, k % 11 == 0),
        (0x11A, pick([0, 0, 0, 1, 3])),
        (0x120, k % 19 == 0),
        (0x19B, k % 23 == 0),
    ]:
        pack(state + i, "b", v)
    pack(state + 0x24, "h", int(k % 5 == 0))
    pack(0xCC27C, "B", pick([0, 0, 1, 2, 4]))
    pack(0xCC250, "I", k)
    pack(0xC3E78, "B", 2)
    pack(0xBE9A0, "B", 2)
    pack(0xBE9A8, "f", 0.5)
    pack(0xBE616, "B", int(k % 7 == 0))
    if linked:
        pack(0xCBFA8 + linked * 812, "B", pick([8, 25, 73]))
    if mode in (8, 9):
        pack(actor + 0x110, "B", 2)
        pack(actor + 0x28, "f", 0)
        pack(actor + 0x3C, "f", 1)
        pack(0xCC27C, "B", 0)
        pack(state + 0x84, "B", 1)
        pack(actor + 0x162, "B", 0)
        pack(actor + 0x104, "B", mode - 8)
    pack(0xD1550, "f", 1.0)
    events = []

    def hook(cpu, pc, size, data):
        a, b, c, e = [r(reg.UC_MIPS_REG_A0 + i) for i in range(4)]
        stack = r(reg.UC_MIPS_REG_SP)
        f, g, h = [read(stack + i) for i in (16, 20, 24)]
        x, y = [r(i) for i in [reg.UC_MIPS_REG_F12, reg.UC_MIPS_REG_F14]]
        if pc == 0x1510E388:
            events.append((pc, a, b))
            pack(c, "f", pick([0, 0.25, 2, 4, 38]))
            pack(e, "f", pick([0, -0.1, 2, 8]))
        elif pc == 0x1510F820:
            events.append((pc, a, b))
            if capture is not None:
                for p, v in [(c, -2), (e, 3.5), (g, 2), (h, 8)]:
                    pack(p, "f", v)
        elif pc == 0x15087EF0:
            events.append((pc, a, b))
        elif pc == 0x1505A630:
            events.append((pc, x, y, c))
            cpu.reg_write(
                reg.UC_MIPS_REG_V0,
                (k * 4096) & 65535
                if capture is not None
                else pick([0, 0x1000, 0x8000, 0xF800]),
            )
        elif pc == 0x1505E650:
            events.append((pc, a, b, c, e, f, g, h))
        elif pc == 0x1505A250:
            events.append((pc, x, y, c, e, f))
            if capture is not None:
                pack(e, "f", -7.5)
                pack(f, "f", 8.25)
        elif pc == 0x1505210C:
            events.append((pc, a, b, c, f))
            pack(e, "f", -7.25)
            cpu.reg_write(reg.UC_MIPS_REG_F0, fword(13.5))
        elif pc == 0x1506E8D8:
            events.append((pc,))
        else:
            raise ValueError(pc)

    for pc in (
        0x1510E388,
        0x1510F820,
        0x15087EF0,
        0x1505A630,
        0x1505E650,
        0x1505A250,
        0x1505210C,
        0x1506E8D8,
    ):
        if capture is None and pc in (0x1510F820, 0x1505A250):
            start = pc - 0x15000000 + 0x2D4B0
            put(pc, rom[start : start + (0xAC if pc == 0x1510F820 else 0x158)])
        else:
            put(pc, bytes.fromhex("03e0000800000000"))
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - entry) // 4),
            begin=entry,
            end=entry + len(code) - 4,
        )
    for i, v in enumerate(
        [actor, fword(pick([11, 80])), fword(-32), pick([0, 0x8000])]
    ):
        u.reg_write(reg.UC_MIPS_REG_A0 + i, v)
    u.reg_write(reg.UC_MIPS_REG_SP, 0x180000)
    u.reg_write(reg.UC_MIPS_REG_RA, stop)

    def snapshot():
        a = u.mem_read(actor, 812)
        s = u.mem_read(state, 428)
        for arr, width, offsets in [
            (
                a,
                4,
                [
                    0x14,
                    0x18,
                    0x1C,
                    0x20,
                    0x28,
                    0x2C,
                    0x30,
                    0x34,
                    0x3C,
                    0x44,
                    0x54,
                    0xB8,
                    0xC4,
                    0x118,
                    0x164,
                    0x168,
                    0x16C,
                    0x170,
                    0x184,
                    0x188,
                    0x31C,
                ],
            ),
            (a, 2, [0x76, 0x7A, 0x84, 0x112]),
            (s, 4, [0, 4]),
            (s, 2, [0x24, 0x3E]),
        ]:
            for i in offsets:
                arr[i : i + width] = arr[i : i + width][::-1]
        return a + s

    if capture is not None:
        capture.extend(
            snapshot()
            + struct.pack(
                "<6I",
                *(r(reg.UC_MIPS_REG_A0 + i) for i in range(1, 4)),
                *(
                    u.mem_read(p, 1)[0]
                    for p in (0xCC27C, 0xCBFA8 + 812, 0xCBFA8 + 1624)
                ),
            )
        )
    u.emu_start(entry, stop, count=5000)
    assert r(reg.UC_MIPS_REG_PC) == stop and r(reg.UC_MIPS_REG_SP) == 0x180000
    if capture is not None:
        return (
            b"".join(struct.pack("<I", x) for event in events for x in event)
            + snapshot()
            + struct.pack("<II", u.mem_read(0xCC27C, 1)[0], read(0xD1580))
        )
    return (
        events,
        bytes(u.mem_read(actor, 812)),
        bytes(u.mem_read(state, 512)),
        bytes(u.mem_read(0xCC27C, 4)),
        bytes(u.mem_read(0xD1580, 4)),
    )


def fword(x):
    return struct.unpack(">I", struct.pack(">f", x))[0]


def native(rom, elf, slot, body):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    total = 512
    cases = bytearray(struct.pack("<I", total))
    for addr, n in [(0x80099304, 11), (0x800990C0, 16)]:
        cases.extend(
            struct.pack(
                f"<{n}I",
                *struct.unpack_from(f">{n}I", elf, elf_slot_offset(elf, addr, 4 * n)),
            )
        )
    want = [replay(rom, elf, slot, k, capture=cases) for k in range(total)]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "candidate.h").write_bytes(body.encode())
        (t / "cases.bin").write_bytes(cases)
        (t / "test.c").write_bytes(
            (Path(__file__).parent / "fixtures/actor_movement_15051558.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.actor=0x20000,--section-start=.movement=0x24000",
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
            ("disable_jump = 6;", "disable_jump = 7;"),
            ("damping = actor->pad54 * 6.0f;", "damping = actor->pad54 * 5.0f;"),
            ("tilt = 2.5f;", "tilt = 3.5f;"),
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
        if line.startswith("../ido/") and f" -o build/{SOURCE}.o.compact " in line
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "scene.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(args[:-3] + ["-o", str(obj), str(src)], cwd=C, check=True)
        raw, refs = payload(obj, NAME)
    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rows, adjusted, reloc = motion_schedule(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">749I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x7EA08:0x7F5BC]
        assert struct.pack(">749I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">749I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class ActorMovement(unittest.TestCase):
    def test_movement(self):
        rom = ROM.read_bytes()
        elf = (C / "build/conker.us.elf").read_bytes()
        slot = rom[0x7EA08:0x7F5BC]
        self.assertEqual(
            struct.unpack_from(">I", rom, 0x7DE7C)[0],
            0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF),
        )
        text = (C / SOURCE).read_text()
        start = text.index("extern f32 D_80099304,")
        body = text[
            start : text.index("#undef MOTION_SOUND", start)
            + len("#undef MOTION_SOUND")
        ]
        code = compile_candidate(body)
        native(rom, elf, slot, body)
        coverage = set()
        calls = 0
        for k in range(2048):
            a = replay(rom, elf, slot, k, coverage)
            b = replay(rom, elf, code, k)
            assert a == b, k
            calls += len(a[0])
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">749I", code), struct.unpack(">749I", slot)
                )
            ),
            659,
        )
        self.assertEqual((calls, len(coverage)), (10091, 745))
