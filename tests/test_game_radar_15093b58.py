"""Verify radar display-list packets, clipping and floor markers."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15093B58
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game_BC510.c"
NAME = "func_15093B58"


def guards(raw, refs):
    w = struct.unpack(">855I", raw)
    order = list(range(855))
    # Hoist the viewport inputs and the zero for a nonnegative texture origin.
    order[143:198] = [
        151,
        150,
        158,
        143,
        144,
        145,
        146,
        147,
        148,
        149,
        153,
        154,
        152,
        155,
        157,
        165,
        156,
        167,
        168,
        159,
        160,
        161,
        162,
        163,
        164,
        171,
        166,
        169,
        172,
        196,
        170,
        315,
        173,
        174,
        175,
        176,
        177,
        178,
        179,
        180,
        181,
        182,
        184,
        183,
        186,
        185,
        187,
        188,
        189,
        190,
        191,
        192,
        193,
        194,
        195,
    ]
    order[198:316] = range(197, 315)
    order[395:398] = [396, 397, 395]
    order[406:408] = [407, 406]
    order[657], order[659] = 659, 657
    assert sorted(order) == list(range(855))
    out = [w[i] for i in order]

    def field(i, k, src, dst):
        assert out[i] >> k & 31 == src, i
        out[i] += (dst - src) << k

    for i in [143, 163, 171, 176]:
        field(i, 16, 4, 6)
    for i in [145, 190, 213]:
        field(i, 16 if i == 145 else 21, 5, 9)
    for i, k in [(171, 11), (216, 16), (237, 21)]:
        field(i, k, 6, 5)
    for i in (146, 147):
        field(i, 16, 14, 25)
    field(147, 21, 14, 25)
    for i in (148, 149, 150):
        field(i, 11, 25, 14)
    field(150, 16, 25, 14)
    field(149, 21, 25, 14)
    # Branch displacements to the common T-coordinate clipping path.
    for i in (301, 303, 314):
        out[i] -= 1
    for i in (388, 393, 548, 553, 566, 568):
        out[i] ^= 2 << (6 if i < 400 else 16)
    field(406, 16, 2, 3)
    for i in (408, 410):
        field(i, 21, 2, 3)
    for i, k, r in [
        (828, 16, 15),
        (831, 21, 15),
        (831, 16, 24),
        (832, 16, 24),
        (833, 21, 24),
    ]:
        field(i, k, 2, r)
    for i, k in [(829, 16), (830, 21), (830, 16), (833, 16)]:
        field(i, k, 15, 14)
    dest = {i * 4: refs[j * 4] for i, j in enumerate(order) if j * 4 in refs}
    rows = []
    for i, x in enumerate(w):
        j = i + int(174 <= i < 315)
        omit = i == 315
        before = ":".join(refs[i * 4][0]) if i * 4 in refs else "-"
        after = ":".join(dest[j * 4][0]) if j * 4 in dest else "-"
        extra = f"0x{w[315]:08X}" if i == 173 else ""
        replacement = x if omit else out[j]
        if x != replacement or before != after or extra or omit:
            rows.append(
                f"game_BC510,func_15093B58,0x{i*4:X},0x{x:08X},0x{replacement:08X},{before},{after},Normalize radar viewport scheduling and register allocation,{extra},,{str(omit).lower()}"
            )
    return rows, out, dest


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/radar_15093b58.c").read_bytes()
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
            ("454", "453"),
            ("0x504244", "0x504245"),
            ("0x25", "0x26"),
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

    helpers = [0x1510D0EC, 0x150859AC, 0x15047D60, 0x15047C00, 0x15085DA8]
    actors, views, cameras, players, coords, dl = (
        0xCC2D0,
        0x110000,
        0x120000,
        0x130000,
        0x140000,
        0x150000,
    )
    pool = rom[0x24293C:0x242954]

    def vm(binary):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, binary)
        u.mem_write(0x9DE7C, pool)
        u.mem_write(0xBE628, struct.pack(">I", views))
        u.mem_write(0xDBFF0, struct.pack(">I", cameras))
        events = []
        seen = set()

        def hook(u, pc, n, user):
            if pc not in helpers:
                seen.add(pc)
                return
            k = helpers.index(pc) + 1
            events.append(k)
            a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4)]
            f = u.reg_read(r.UC_MIPS_REG_F12) & 0xFFFFFFFF
            if k == 1:
                events.extend([a, b, c, e])
                u.reg_write(
                    r.UC_MIPS_REG_V0, 0x80000000 if scenario == 0 else 0x80304000
                )
            elif k == 2:
                events.extend([a, b])
                u.reg_write(r.UC_MIPS_REG_V0, int((scenario + a + b) % 7 != 0))
            elif k in (3, 4):
                events.append(f)
                u.reg_write(
                    r.UC_MIPS_REG_F0,
                    [0, 0x3F800000, 0, 0xBF800000][(scenario + k - 3) % 4],
                )
            else:
                events.append(f)
                u.reg_write(
                    r.UC_MIPS_REG_V0,
                    int(struct.unpack(">f", struct.pack(">I", f))[0]) & 0xFFFFFFFF,
                )

        for p in helpers:
            u.mem_write(p, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
        u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(binary) - 1)

        def run(mem):
            events.clear()
            for p, v in mem.items():
                u.mem_write(p, bytes(v))
            u.mem_write(dl, bytes([0xCD]) * 12288)
            for i, v in enumerate([dl, step, coords, 0x2C30]):
                u.reg_write(r.UC_MIPS_REG_A0 + i, v & 0xFFFFFFFF)
            u.mem_write(0x180010, struct.pack(">I", inset))
            u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
            u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, 0x15000040, count=80000)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
            )
            n = u.reg_read(r.UC_MIPS_REG_V0) - dl
            assert (
                0 <= n < 12288
                and not n % 8
                and u.mem_read(dl + n, 12288 - n) == bytes([0xCD]) * (12288 - n)
            )
            return struct.unpack(">%dI" % (n // 4), u.mem_read(dl, n)), tuple(events)

        return run, seen

    retail, coverage = vm(slot)
    candidate, _ = vm(code)
    total = 96
    inputs = bytearray(struct.pack("<I6I", total, *struct.unpack(">6I", pool)))
    want = bytearray()
    for scenario in range(total):
        i = scenario
        inset = i % 2
        scale = [1, 1.5, 0.75][(i // 2) % 3]
        step = int(1024 / scale) * (-1 if i % 13 == 0 else 1)
        inputs.extend(struct.pack("<ii", step, inset))
        mem = {
            actors: bytearray(25 * 812),
            views: bytearray(384 * 4),
            cameras: bytearray(2464 * 4),
            players: bytearray(256 * 4),
            coords: bytearray(72),
            0x8FD90: bytearray(1),
            0x8FD8C: bytearray(1),
            0xE0BCC: bytearray(2),
            0x8FE1C: bytearray(4),
            0xAB62C: bytearray(range(24)),
        }

        def put(p, k, t, v):
            struct.pack_into(">" + t, mem[p], k, v)

        put(0x8FD90, 0, "B", [1, 2, 4, 0, 1, 2][(i // 6) % 6])
        put(0x8FD8C, 0, "B", 4)
        put(0xE0BCC, 0, "H", i % 5)
        put(0x8FE1C, 0, "f", scale)
        for j in range(33):
            put(coords, j * 2, "h", int(j * scale))
        for j in range(25):
            a = 812 * j
            put(
                actors,
                a,
                "I",
                0 if j % 8 == 7 else 37 if j < 4 and (i + j) % 5 == 0 else 1,
            )
            put(actors, a + 20, "f", j * 67 if j != 13 else 10000)
            put(actors, a + 24, "f", j % 3 - 1)
            put(actors, a + 28, "f", -j * 95)
            put(actors, a + 0x328, "B", j % 9)
            put(actors, a + 0x1CA, "B", int((i + j) % 9 != 0))
            if j < 4:
                put(actors, a + 0x318, "I", cameras + j * 2464 if i % 4 else 0)
                put(actors, a + 0x31C, "I", players + j * 256)
                put(players, j * 256 + 117, "B", 161 if (i + j) % 11 == 0 else 1)
                put(cameras, j * 2464 + 573, "B", 3 if i % 3 else 0)
                put(cameras, j * 2464 + 892, "f", i + j * 15)
                put(views, j * 384 + 48, "f", [20, 140, 310][(i + j) % 3])
                put(views, j * 384 + 36, "f", [0, -45, 100][(i // 3 + j) % 3])
        for p, v in mem.items():
            buf = bytearray(v)
            if p == actors:
                offsets = [
                    812 * j + k for j in range(25) for k in [0, 20, 24, 28, 792, 796]
                ]
            elif p == views:
                offsets = [384 * j + k for j in range(4) for k in [36, 48]]
            elif p == cameras:
                offsets = [2464 * j + 892 for j in range(4)]
            elif p == coords:
                offsets = range(0, 72, 2)
            else:
                offsets = [0] if len(v) in (2, 4) else []
            n = 2 if p == coords or len(v) == 2 else 4
            for k in offsets:
                buf[k : k + n] = buf[k : k + n][::-1]
            inputs.extend(buf)
        result = retail(mem)
        assert result == candidate(mem), i
        words, events = result
        data = (len(words), *words, *events)
        want.extend(struct.pack("<%dI" % len(data), *data))
    print("cases", total, len(coverage), len(want))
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
        and line.endswith(" build/" + SOURCE)
        and "-Wo,-loopunroll,0" not in line
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "orbit.c"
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
        struct.pack(">855I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0xC1008:0xC1D70]
    assert struct.pack(">855I", *adjusted) == retail[:-12]
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">855I", *bound_blob(padded, bindings, symbols, elf_order=True))
        == retail[:-12]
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
class Radar(unittest.TestCase):
    def test_radar(self):
        rom = ROM.read_bytes()
        slot = rom[0xC1008:0xC1D70]
        self.assertEqual(
            rom[0xBD4B0:0xBD4B4],
            struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)),
        )
        text = (C / SOURCE).read_text()
        self.assertEqual(rom[0xC0C84:0xC0C88], rom[0xBD4B0:0xBD4B4])
        self.assertEqual(rom[0xC0C88:0xC0C8C], bytes.fromhex("afa00010"))
        self.assertEqual(slot[-12:], bytes(12))
        start = text.index("extern s8 D_8008FD90, D_8008FD8C;")
        body = text[start : text.index("#undef RADAR_ACTOR", start) + 18]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">855I", code), struct.unpack(">855I", slot[:-12])
                )
            ),
            665,
        )
        replay(slot, code, body, rom)
