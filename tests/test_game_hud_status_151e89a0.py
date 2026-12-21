"""Verify HUD display lists, selection and warning flags."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x151E89A0
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_215960.c"
NAME = "func_151E89A0"


def guards(raw, refs):
    w = struct.unpack(">819I", raw)
    order = list(range(len(w)))

    def permute(start, indices):
        assert sorted(indices) == list(range(start, start + len(indices)))
        order[start : start + len(indices)] = indices

    permute(41, [43, 42, 41])
    permute(
        141,
        [
            146,
            142,
            141,
            143,
            148,
            147,
            149,
            145,
            151,
            152,
            144,
            153,
            154,
            155,
            156,
            157,
            158,
            159,
            160,
            161,
            162,
            163,
            150,
            165,
            166,
            167,
            164,
        ],
    )
    permute(177, [181, 178, 179, 180, 177])
    permute(290, [296, 290, 292, 293, 294, 295, 291])
    order[352], order[362] = 362, 352
    permute(376, [380, 376, 377, 383, 378, 379, 381, 382])
    permute(561, [563, 561, 562, 564])
    permute(571, [574, 571, 573, 572])
    permute(635, [638, 636, 637, 639, 640, 641, 642, 643, 644, 645, 635])
    permute(746, [757, 747, 746, 749, 748, 750, 751, 752, 753, 754, 756, 755])
    permute(765, [777, 767, 765, 766, 769, 770, 768, 771, 772, 773, 774, 776, 775])
    out = [w[j] for j in order]
    dest = {4 * i: refs[4 * j] for i, j in enumerate(order) if 4 * j in refs}
    for i in (143, 147):
        k = 4 * i
        assert dest[k][0][1] == ".rodata"
        dest[k] = [(dest[k][0][0], "D_800ABAD8")]
    # The nonzero digit path uses the column calculation as a likely delay slot.
    assert out[363] == 0x14400005 and out[364] == 0x01204025 and out[366] == 0x304E0003
    out[363] += 0x40000001
    out[364] = out[366]
    out[561] += 2
    # Fold the warning texture increment into its LO16 addend and save the flags.
    assert out[638] >> 16 == 0xAFB8 and out[635] == 0x27380001 and out[637] & 65535 == 0
    out[634] -= 1
    out[635] = (24 << 21) | (17 << 11) | 0x25
    out[637] += 1
    out[638] += 1 << 16
    for i in (747, 766):
        assert out[i] & 65535 == 48 and out[i - 1] & 65535 == 0xFFF0
        out[i] += 16

    def rename(begin, end, mapping):
        for i in range(begin, end + 1):
            value = out[i]
            op = value >> 26
            fields = (21, 16, 11) if op == 0 else () if op in (2, 3, 17) else (21, 16)
            for bit in fields:
                reg = (value >> bit) & 31
                out[i] += (mapping.get(reg, reg) - reg) << bit

    rename(157, 161, {25: 15, 15: 24, 24: 25})
    rename(269, 269, {13: 25})
    rename(362, 373, {9: 24, 15: 13})
    rename(376, 392, {13: 15, 24: 14, 12: 15, 14: 12})
    rename(397, 403, {15: 24, 24: 13})
    rename(417, 427, {13: 15, 24: 13, 14: 25, 12: 14, 25: 24, 15: 12})
    # The palette, tile and icon setup share a cycle of three temporaries.
    for begin, end in [(430, 608), (611, 617), (619, 634), (641, 741)]:
        rename(begin, end, {13: 25, 25: 24, 24: 13})
    for i in (446, 580, 629, 632, 633):
        rename(i, i, {17: 24})
    for i in (609, 610, 618):
        rename(i, i, {3: 8})
    rename(636, 638, {25: 13})
    rename(743, 757, {14: 6, 15: 12, 25: 15, 12: 14})
    rename(762, 801, {14: 6, 15: 14, 25: 12, 12: 25, 24: 15, 13: 24})
    rename(781, 788, {6: 13})
    rows = []
    for i, x in enumerate(w):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * i][0]) if 4 * i in dest else "-"
        if x != out[i] or before != after:
            rows.append(
                f"generated_215960,func_151E89A0,0x{i*4:X},0x{x:08X},0x{out[i]:08X},{before},{after},Bind HUD distance and normalize digit and icon code scheduling,,,false"
            )
    return rows, out, dest


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/hud_status_151e89a0.c").read_bytes()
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
            ("6250000.0f", "6250001.0f"),
            ("digit_x += 0x18", "digit_x += 0x17"),
            ("D_8008FDC0 & 1)", "D_8008FDC0 & 2)"),
        ]:
            assert old in body
            (t / "candidate.h").write_text(body.replace(old, new))
            subprocess.run(cmd, cwd=ROOT, check=True)
            assert subprocess.check_output([str(t / "test")]) != want, old


def replay(slot, code, body, rom):
    from unicorn import (
        Uc,
        UC_ARCH_MIPS,
        UC_MODE_MIPS32,
        UC_MODE_BIG_ENDIAN,
        UC_HOOK_CODE,
        mips_const as r,
    )
    import random

    start = 0x151E89A0
    dl = 0x130000

    def case(i):
        rng = random.Random(i + start)
        pick = rng.choice
        flags = pick([0, 1, 8, 9, 0x4000, 0x8000, 0xC009, 0xFFFF, rng.randrange(65536)])
        rows = pick([0, 1, 2, 3, 4])
        values = [
            pick([0, 1, 9, 10, 99, 100, 105, 1001, 12034, 99999]) for _ in range(4)
        ]
        actors = []
        for j in range(pick([0, 1, 2, 3, 4])):
            actors.append(
                (
                    pick([0, 1]),
                    pick([0, 32]),
                    pick([0, 1, 2, 255]),
                    pick([0, 1]),
                    pick([0, 0x25, 0xA5]),
                    pick([0, 2499, 2500, 2501, -10]),
                    pick([0, 0, 10, 4000]),
                )
            )
        return (
            flags,
            rows,
            actors,
            values,
            pick([0, 10, 11, 25, 31]),
            pick([0, 1]),
            pick([0, 128, 255, 511]),
            pick([0, 0, 0, 1, 2, 4, 7]),
            pick([0, 0, 0, 1, 8, 9, 0x4000]),
        )

    def vm(code):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        put = u.mem_write
        read = u.mem_read
        reg = u.reg_read
        put(start, code)
        for pa, size in [(0x9006C, 8), (0xABA90, 16), (0xABAD8, 4)]:
            off = pa + 0x1A4AC0
            put(pa, rom[off : off + size])
        events = []
        coverage = set()

        def store(pa, fmt, *args):
            put(pa, struct.pack(">" + fmt, *args))

        helpers = {
            0x15086D48: 1,
            0x15086CBC: 4,
            0x1510D0EC: 4,
            0x150859AC: 2,
            0x151E86E4: 10,
            0x151E966C: 5,
            0x151E9D18: 3,
        }

        def hook(u, pc, size, data):
            if pc not in helpers:
                coverage.add(pc)
                return
            args = [reg(r.UC_MIPS_REG_A0 + i) for i in range(4)] + list(
                struct.unpack(">6I", read(reg(r.UC_MIPS_REG_SP) + 16, 24))
            )
            a, b, c, e = args[:4]
            value = 0
            if pc == 0x15086D48:
                value = 0x112200
            elif pc == 0x15086CBC:
                for p, v in zip([b, c, e], [0.0, 5.0, 0.0]):
                    store(p, "f", v)
            elif pc == 0x1510D0EC:
                value = (
                    0x80000000
                    if fail & {0xD10: 4, 0xD11: 4, 0xD14: 1, 0xD16: 2, 0xD17: 2}[a]
                    else 0x80100000 + a * 16
                )
            elif pc == 0x150859AC:
                value = values[a]
            else:
                assert dl <= a < dl + 4096
                value = a + (24 if pc == 0x151E86E4 else 16)
            if change and pc in (0x1510D0EC, 0x150859AC, 0x151E86E4):
                store(0x8FDC0, "H", struct.unpack(">H", read(0x8FDC0, 2))[0] ^ change)
            if pc == 0x15086CBC:
                assert len({b, c, e}) == 3 and all(
                    0x180000 - 344 <= p < 0x180000 and p % 4 == 0 for p in (b, c, e)
                )
                args[1:4] = [0, 1, 2]
            events.append((hex(pc), args[: helpers[pc]], value))
            u.reg_write(r.UC_MIPS_REG_V0, value)

        for pc in helpers:
            put(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=start, end=start + len(code) - 1)
        values = []
        fail = change = 0

        def run(data):
            nonlocal values, fail, change
            flags, rows, actors, values, tick, layout, alpha, fail, change = data
            events.clear()
            store(0x8FDC0, "H", flags)
            store(0x8FDBC, "H", 0x8123)
            store(0x82FA0, "I", layout)
            store(0xE0BB0, "b", rows)
            store(0xE0BCC, "H", 0xFACE)
            store(0x8FD8C, "b", len(actors))
            store(0xBE9AC, "I", tick)
            for j, (active, owner, sel, marked, kind, x, z) in enumerate(actors):
                q = 0xCC2D0 + 812 * j
                s = 0x100000 + j * 0x200
                store(q + 0x31C, "I", s)
                store(q + 0x13C, "B", active)
                store(q + 0x128, "B", sel)
                store(q + 0x2E4, "I", marked)
                store(q + 20, "fff", x, 0, z)
                store(s + 0x128, "B", owner)
                store(s + 0x75, "B", kind)
            put(dl, b"\x55" * 4096)
            for k, v in [
                (r.UC_MIPS_REG_SP, 0x180000),
                (r.UC_MIPS_REG_RA, 0x15000040),
                (r.UC_MIPS_REG_A0, dl),
                (r.UC_MIPS_REG_A1, 0),
                (r.UC_MIPS_REG_A2, alpha),
            ]:
                u.reg_write(k, v)
            u.emu_start(start, 0x15000040, count=20000)
            assert (
                reg(r.UC_MIPS_REG_PC) == 0x15000040
                and reg(r.UC_MIPS_REG_SP) == 0x180000
            )
            return (
                list(events),
                reg(r.UC_MIPS_REG_V0),
                read(0x8FDBC, 6) + read(0xE0BCC, 2),
                read(dl, 4096),
            )

        return run, coverage

    a, c = vm(slot)

    b, _ = vm(code)
    count = 0

    def pack(*args):
        return struct.pack("<%dI" % len(args), *(x & 0xFFFFFFFF for x in args))

    inputs = bytearray(pack(1024, *rom[0x234B2C:0x234B34], *rom[0x250550:0x250560]))
    want = bytearray()
    for i in range(2048):
        data = case(i)
        m = a(data)
        n = b(data)
        assert m == n, i
        count += len(m[0])
        if i < 1024:
            flags, rows, actors, values, tick, layout, alpha, fail, change = data
            inputs += pack(
                flags, rows, len(actors), tick, layout, alpha, fail, change, *values
            )
            for actor in actors:
                inputs += pack(*actor)
            for pc, args, value in m[0]:
                want += pack(int(pc, 16), *args)
            state = struct.unpack(">4H", m[2])
            want += pack(
                m[1], state[0], state[2], state[3], *struct.unpack(">1024I", m[3])
            )
    assert (count, len(c)) == (16482, 806)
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
        src = Path(tmp) / "hud_status.c"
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
        subprocess.run(
            [
                "mips-linux-gnu-objcopy",
                "-O",
                "binary",
                "-j",
                ".rodata",
                str(obj),
                str(src),
            ],
            check=True,
        )
        pool = src.read_bytes()
        assert pool[:4] == ROM.read_bytes()[0x250598:0x25059C] == struct.pack(
            ">f", 6250000.0
        ) and not any(pool[4:])

    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    symbols[".rodata"] = 0x800ABAD8
    words = bound_blob(raw, refs, symbols, elf_order=True)
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    rows, adjusted, reloc = guards(raw, refs)

    ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
    assert [line for line in ledger if f",{NAME}," in line] == rows
    adjusted = bound_blob(
        struct.pack(">819I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x215E50:0x216B1C]
    assert struct.pack(">819I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">819I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class HudStatus(unittest.TestCase):
    def test_hud_status(self):
        rom = ROM.read_bytes()
        slot = rom[0x215E50:0x216B1C]
        self.assertEqual(rom[0x2185B8:0x2185BC], bytes.fromhex("0d47a268"))
        text = (C / SOURCE).read_text()
        start = text.index(
            "Gfx *func_151E89A0(Gfx *display_list, s32 unused, s32 alpha) {"
        )
        body = text[start : text.index("\n}", start) + 2]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">819I", code), struct.unpack(">819I", slot)
                )
            ),
            560,
        )
        replay(slot, code, body, rom)
