"""Verify the team setup, its IDO schedule and native display commands."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x151E1744
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_20AE20.c"
NAME = "func_151E1744"


def team_schedule(raw, refs):
    words = list(struct.unpack(">720I", raw))
    out = words.copy()
    dest = dict(refs)

    def rename(start, end, roles):
        for i in range(start, end):
            x = out[i]
            op = x >> 26
            if op in (2, 3):
                continue
            for shift in (21, 16, 11) if not op else (21,) if op == 1 else (21, 16):
                reg = (x >> shift) & 31
                x += (roles.get(reg, reg) - reg) << shift
            out[i] = x

    # IDO's four initial horizontal offsets occupy .data+16.
    assert words[12] & 65535 == 16
    for i, kind in [(11, "HI16"), (12, "LO16")]:
        assert refs[4 * i] == [("R_MIPS_" + kind, ".data")]
        dest[4 * i] = [("R_MIPS_" + kind, "D_8008FF34")]
    out[12] -= 16
    # Schedule the limit pointer after all four color stores.
    rename(84, 85, {5: 4})
    rename(87, 88, {4: 3})
    out[87:94] = out[88:94] + [out[87]]
    dest[92 * 4] = dest.pop(93 * 4)
    rename(100, 113, {3: 5, 4: 3, 5: 4})
    # Post-increment the occupancy pointer in the loop delay slot.
    assert words[124] == 0x24630001 and words[125] == 0xA060FFFF
    out[124], out[125], out[127] = words[125] & 0xFFFF0000, words[127], words[124]
    rename(240, 395, {9: 8})
    rename(261, 316, {3: 5, 5: 3})
    rename(308, 316, {8: 4})
    rename(320, 359, {4: 5, 3: 4, 5: 3})
    rename(372, 395, {2: 4, 4: 2})
    out[372:375] = out[373:375] + [out[372]]
    out[423], out[424] = out[424], out[423]
    # Color lookup, label selection and roster temporaries.
    rename(508, 516, {24: 14, 14: 8})
    rotate = {14: 25, 25: 15, 15: 24, 24: 14}
    rename(521, 529, rotate)
    rename(573, 577, {3: 8})
    rename(577, 587, rotate)
    rename(601, 629, rotate)
    rename(650, 652, rotate)
    rename(671, 711, rotate)
    rename(679, 682, {3: 2})
    rows = []
    for i, (x, y) in enumerate(zip(words, out)):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * i][0]) if 4 * i in dest else "-"
        if x != y or before != after:
            note = (
                "Bind team roster offsets"
                if i in (11, 12)
                else "Normalize team setup register allocation and independent scheduling"
            )
            rows.append(
                f"generated_20AE20,func_151E1744,0x{i * 4:X},0x{x:08X},0x{y:08X},{before},{after},{note},,,false"
            )
    return rows, out, dest


def replay(code, k, elf, capture=None, coverage=None):
    import random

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

    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_map(0x15000000, 0x300000)
    entry = 0x151E1744
    stop = 0x15000100
    put = u.mem_write

    def pack(p, f, *a):
        put(p, struct.pack(">" + f, *a))

    def read(p, size=1):
        return int.from_bytes(u.mem_read(p, size), "big")

    def take(*items):
        if capture is not None:
            capture.extend(struct.pack(f"<{len(items)}I", *items))

    put(entry, code)
    rng = random.Random(k)
    state = 0x30000
    pack(0x8FDD4, "I", state)
    for p, n in [(0x8FF34, 4), (0xAB710, 60), (0xAB62C, 30)]:
        off = elf_slot_offset(elf, 0x80000000 + p, n)
        put(p, elf[off : off + n])
    rule = k % 5
    mode = (k // 5) % 16
    human = 1 + ((k // 80) % 4)
    mask = rng.choice([0, 16, 32, 64, 128, 192, 240, 48])
    if mode in (0, 1):
        mask = 16 << mode
    alpha = rng.choice([0, 1, 31, 32, 33, 128, 224, 255]) if mode >= 2 else 255
    fade = rng.choice([1, 2, 4]) if mode in (2, 3, 4) else -1
    delta = rng.choice([1, 2, 3])
    pack(0xE0A95, "Bb", alpha, fade)
    pack(0xBE9E4, "i", delta)
    pack(0x8FE40, "b", human)
    pack(state + 0x20, "H", mask)
    pack(state + 0x42, "b", 1)
    pack(0xAB691 + 10, "b", rule)
    extra = rng.randrange(6)
    balance = rng.randrange(-5, 6)
    pack(0x8FDA0, "b", extra)
    pack(0x8FDC4, "b", balance)
    teams = read(0xAB710 + rule * 12)
    take(rule, human, mask, alpha, fade & 255, delta, extra, balance & 255)
    order = list(range(4))
    rng.shuffle(order)
    for i in range(4):
        keys = rng.randrange(16)
        pack(state + 0x22 + i * 2, "H", keys)
        controller = order[i] if i < human else -1
        if mode == 5 and i == 0:
            controller = -2
        pack(0x8FE44 + i, "b", controller)
        team = (i + k) % teams
        pack(0xE0C00 + i, "b", team)
        take(keys, controller & 255, team)
    events = []

    def hook(cpu, pc, n, data):
        a, b, c, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        f = read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 4)
        val = 0
        if pc == 0x151E24F0:
            pack(a, "4i", 3, 1, 2, 0)
            val = k % 2
            events.append((pc,))
        elif pc == 0x1504332C:
            events.append((pc, a, b, c, e))
        elif pc == 0x150432FC or pc == 0x15042E3C:
            events.append((pc, a, b))
        elif pc in (0x10010F30, 0x15042D94):
            events.append((pc, a, b, c, e, f))
        else:
            raise ValueError(hex(pc))
        cpu.reg_write(UC_MIPS_REG_V0, val)

    for pc in (0x151E24F0, 0x1504332C, 0x150432FC, 0x15042E3C, 0x10010F30, 0x15042D94):
        put(pc, bytes.fromhex("03e0000800000000"))
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - entry) // 4),
            begin=entry,
            end=entry + len(code) - 4,
        )
    u.reg_write(UC_MIPS_REG_RA, stop)
    u.reg_write(UC_MIPS_REG_SP, 0x180000)
    u.emu_start(entry, stop, count=10000)
    assert (
        u.reg_read(UC_MIPS_REG_PC) == stop and u.reg_read(UC_MIPS_REG_SP) == 0x180000
    ), k
    return (
        events,
        (
            read(0xE0A95),
            read(0xE0A96),
            read(0x8FDA0),
            read(0x8FDC4),
            read(0xE0BB0),
            read(0xE0BB1),
            read(0xE0B94),
            read(0xE0A88, 4),
            read(0x8FD74),
            read(state + 0x20, 2),
            read(state + 0x3F),
            *u.mem_read(0xE0BC8, 4),
            *u.mem_read(0x8FE44, 16),
            *u.mem_read(0xE0C00, 16),
        ),
    )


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
        if line.startswith("../ido/") and ".paired.compact" in line
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "team.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(args[:-3] + ["-o", str(obj), str(src)], cwd=C, check=True)
        raw, refs = payload(obj, NAME)
    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY
    symbols[".data"] = symbols["D_8008FF34"] - 16
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rows, adjusted, reloc = team_schedule(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">720I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x20EBF4:0x20F734]
        assert struct.pack(">720I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">720I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class TeamSetup(unittest.TestCase):
    def test_team_setup(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rom = ROM.read_bytes()
        elf = (C / "build/conker.us.elf").read_bytes()
        slot = rom[0x20EBF4:0x20F734]
        self.assertEqual(
            struct.unpack_from(">I", rom, 0x20C5A4)[0],
            0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF),
        )
        text = (C / SOURCE).read_text()
        start = text.index("extern s8 D_800E0BB0, D_800E0BC8[];")
        body = text[
            start : text.index("#undef TEAM_SIZE", start) + len("#undef TEAM_SIZE")
        ]
        direct = compile_candidate(body)
        negative = compile_candidate(
            body.replace("x = step >> 1;", "x = step >> 2;"), body
        )
        self.assertNotEqual(replay(slot, 0, elf), replay(negative, 0, elf))
        capture = bytearray()
        for addr, size in [(0x800AB710, 60), (0x800AB62C, 30)]:
            pos = elf_slot_offset(elf, addr, size)
            capture.extend(struct.pack(f"<{size}I", *elf[pos : pos + size]))
        refs = []
        coverage = set()
        calls = 0
        for k in range(640):
            result = replay(slot, k, elf, capture, coverage)
            self.assertEqual(replay(direct, k, elf), result, k)
            events, state = result
            calls += len(events)
            refs.append((*[v for event in events for v in event], *state))
        self.assertEqual(calls, 16755)
        self.assertEqual(len(coverage), 707)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "cases.bin").write_bytes(capture)
            (folder / "candidate.h").write_text(body)
            fixture = Path(__file__).parent / "fixtures/team_setup_151e1744.c"
            for opt in ("-O0", "-O2"):
                exe = folder / "test"
                subprocess.run(
                    native_command(opt)
                    + ["-I", tmp, "-Wa,-I," + tmp, str(fixture), "-o", str(exe)],
                    check=True,
                    cwd=ROOT,
                )
                data = subprocess.check_output([exe])
                pos = 0
                for k, ref in enumerate(refs):
                    n = struct.unpack_from("<I", data, pos)[0]
                    self.assertEqual(n, len(ref) + 1, (opt, k))
                    self.assertEqual(
                        struct.unpack_from(f"<{len(ref)}I", data, pos + 4),
                        ref,
                        (opt, k),
                    )
                    pos += 4 * n
                self.assertEqual(pos, len(data))
