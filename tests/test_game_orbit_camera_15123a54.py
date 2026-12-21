"""Verify orbit collision, smoothing and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15123A54
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game_14FF90.c"
NAME = "func_15123A54"


def guards(raw, refs):
    import struct

    w = struct.unpack(">839I", raw)
    out = list(w)
    dest = refs.copy()
    # Keep the increment's masked byte in v1 until the final selection.
    for i in (86,):
        out[i] += 1 << 16
    for i in (87, 93, 94):
        out[i] += 1 << (16 if i == 93 else 21)
    out[274] -= 12 << 6
    out[277] -= (12 << 16) + (12 << 11)
    # A likely branch preloads the same halfword as the shared successor.
    # Restore ordinary branches to the load with a neutral delay slot.
    for i, flag in ((346, 1 << 17), (500, 1 << 30)):
        assert i + 1 + (w[i] & 65535) == 562 and w[i + 1] == w[561] == 0x960907F4
        out[i] -= flag + 1
        out[i + 1] = 0
    out[419:421] = w[419:421][::-1]
    out[456:463] = w[461:463] + w[456:461]
    out[800] -= 2 << 16
    out[806] -= (2 << 6) + (2 << 16)
    out[809] -= 2 << 16
    out[810] += (4 << 6) - (2 << 11) - (2 << 16)
    out[811] += (4 << 16) + (4 << 11)
    rows = []
    for i, x in enumerate(w):
        if out[i] != x:
            assert i * 4 not in refs
            rows.append(
                f"game_14FF90,func_15123A54,0x{i*4:X},0x{x:08X},0x{out[i]:08X},-,-,Normalize orbit camera registers and collision delay slots,,,false"
            )
    return rows, out, dest


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/orbit_camera_15123a54.c").read_bytes()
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
            ("distance < 50.0f", "distance < 90.0f"),
            ("/ requestedRadius", "/ (requestedRadius + 1.0f)"),
            ("= savedRadius;", "= savedRadius + 1.0f;"),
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
    pool = rom[0x247F9C:0x247FBC]
    cam = 0x110000
    helpers = [
        0x15047D60,
        0x15047C00,
        0x150ADA20,
        0x15124B18,
        0x150495B0,
        0x15049688,
        0x150AC9C0,
        0x15048F90,
        0x150AD8B0,
        0x1504917C,
        0x150AD900,
    ]

    def vm(binary):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, binary)
        u.mem_write(0xA34DC, pool)
        events = []
        seen = set()

        def hook(u, pc, n, user):
            if pc not in helpers:
                seen.add(pc)
                return
            id = helpers.index(pc) + 1
            events.append(id)
            a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4)]
            stack = struct.unpack(
                ">11I", u.mem_read(u.reg_read(r.UC_MIPS_REG_SP) + 16, 44)
            )

            def vec(p):
                events.extend(struct.unpack(">3I", u.mem_read(p, 12)))

            if id in (1, 2):
                events.append(u.reg_read(r.UC_MIPS_REG_F12) & 0xFFFFFFFF)
                u.reg_write(r.UC_MIPS_REG_F0, 0 if id == 1 else 0x3F800000)
            elif id == 3:
                u.reg_write(r.UC_MIPS_REG_V0, scenario & 1)
            elif id == 4:
                events.append(a - cam)
            elif id in (5, 6):
                events.extend([a - cam, b, c - cam, e, *stack[:2]])
                if not scenario & 2:
                    u.mem_write(a, struct.pack(">I", b))
            elif id == 7:
                events.extend(
                    [
                        u.reg_read(r.UC_MIPS_REG_F12) & 0xFFFFFFFF,
                        u.reg_read(r.UC_MIPS_REG_F14) & 0xFFFFFFFF,
                        c,
                        e,
                        *stack[:3],
                        *stack[8:],
                    ]
                )
                u.mem_write(stack[3], struct.pack(">9h", *range(-4, 5)))
                for p, f in zip(
                    stack[4:8],
                    [
                        4 if trace[0] and scenario & 4 else 0,
                        0,
                        12,
                        36 if scenario & 8 else 100,
                    ],
                ):
                    u.mem_write(p, struct.pack(">f", f))
                u.reg_write(r.UC_MIPS_REG_V0, int(not scenario & (16 << trace[0])))
                trace[0] += 1
            elif id in (8, 9):
                vec(a)
                vec(b)
                u.mem_write(c, bytes(u.mem_read(b if id == 8 else a, 12)))
            elif id == 10:
                vec(a)
                assert a == b
            else:
                events.extend(struct.unpack(">I", u.mem_read(p, 4))[0] for p in (a, b))
                u.reg_write(r.UC_MIPS_REG_F0, 0 if scenario & 64 else 0x3F800000)

        for pc in helpers:
            u.mem_write(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(binary) - 1)
        trace = [0]

        def run(mem):
            trace[0] = 0
            events.clear()
            for p, v in mem.items():
                u.mem_write(p, bytes(v))
            u.reg_write(r.UC_MIPS_REG_A0, cam)
            u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
            u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
            u.reg_write(r.UC_MIPS_REG_S0, 0x12345678)
            u.emu_start(ENTRY, 0x15000040, count=1700)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
                and u.reg_read(r.UC_MIPS_REG_S0) == 0x12345678
            )
            return u.mem_read(cam, 0x9A0), u.mem_read(0x140000, 2), tuple(events)

        return run, seen

    retail, coverage = vm(slot)
    candidate, _ = vm(code)

    def swap(data):
        result = bytearray(data)
        for offset in (0x36C, 0x3D0, 0x3D4):
            result[offset : offset + 4] = bytes(4)
        for n, fields in [
            (2, "298 36A 73C 7F4 920"),
            (
                4,
                "2C 84 258 2A4 2A8 2AC 2BC 2C0 2C4 2F8 300 348 354 370 374 37C 39C 3B4 3B8 5F0 604 6F8 7B4 7B8 7E0 844 8E0 8E8 964 968 974 978 984 988",
            ),
        ]:
            for key in fields.split():
                p = int(key, 16)
                result[p : p + n] = result[p : p + n][::-1]
        return result

    total = 768
    inputs = bytearray(struct.pack("<I8f", total, *struct.unpack(">8f", pool)))
    want = bytearray()
    for i in range(total):
        scenario = pick([0, 0, 0, 1, 2, 4, 6, 8, 16, 32, 64]) if i else 0
        data = bytearray(0x9A0)

        def put(pos, val, t="f"):
            struct.pack_into(">" + t, data, pos, val)

        for p, v in [(0x36C, 0x140000), (0x3D0, 0x120000), (0x3D4, 0x130000)]:
            put(p, v, "I")
        for p, v in [
            (0x374, 256),
            (0x348, 128),
            (0x300, 800),
            (0x2A4, 16),
            (0x2A8, 40),
            (0x2AC, -70),
            (0x2BC, 24),
            (0x2C0, 160),
            (0x2C4, 8),
            (0x7B4, 1),
            (0x37C, 25),
            (0x39C, 0.5),
            (0x7E0, -1),
        ]:
            put(p, v)
        data[0x23E] = 3
        if i:
            for p, choices in [
                (0x2C, [0, 1, 1, 0x40, 0x80, 0x100, 0x403, 0x2000]),
                (0x84, [0, 0, 0x1000, 0x40000, 0x200000]),
                (0x5F0, [0, 16, 64, 128]),
                (0x7B8, [0, 0, 0, 20]),
                (0x8E8, [1, 12, 180]),
            ]:
                put(p, pick(choices), "I")
            for p, choices in [
                (0x298, [0, 0, 1]),
                (0x36A, [0, 0, 3, 4]),
                (0x73C, [0, 0, 1]),
                (0x7F4, [0, 0, 0, 0, 1]),
                (0x920, [0, 64]),
            ]:
                put(p, pick(choices), "H")
            for p in [0x23C, 0x3E8, 0x8EC, 0x92C]:
                data[p] = pick([0, 0, 0, 1])
            data[0x23E] = pick([3, 3, 12, 9, 56, 57, 55, 59, 18, 21, 38, 58, 0])
            data[0x8E4] = pick([0, 0, 1, 14, 15])
            put(0x6F8, pick([0, 0, 80, 400]))
        vals = [
            pick([0, 4, 16, 19, 7]),
            210,
            pick([0, 1]),
            pick([0, 1]),
            int(i % 43 == 42),
            pick([0, 0, 1]),
            pick([0, 0, 1]),
            pick([1, 2]),
            pick([0, 1]),
            350,
            scenario,
        ]
        if not i:
            vals = [0, 210, 0, 0, 0, 0, 0, 1, 0, 350, 0]
        mem = {cam: data}
        for p, t, v in zip(
            [
                0x140000,
                0x120040,
                0x120102,
                0x130095,
                0xC3671,
                0xBE616,
                0xBEA0C,
                0xBEA08,
                0x895B0,
                0xDC000,
            ],
            "HfBBBBBIff",
            vals,
        ):
            mem[p] = struct.pack(">" + t, v)
        expected = retail(mem)
        assert expected == candidate(mem), i
        state, buttons, events = expected
        if not i:
            assert state[0x600] == 1 and struct.unpack_from(">f", state, 0x348)[0] == 44
        inputs += swap(data) + struct.pack("<HfBBBBBIffI", *vals)
        want += swap(state) + buttons[::-1] + struct.pack(f"<{len(events)}I", *events)
    print(total, len(coverage))
    assert len(coverage) > 720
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
        struct.pack(">839I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x150F04:0x151C20]
    assert struct.pack(">839I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">839I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class OrbitCamera(unittest.TestCase):
    def test_orbit(self):
        rom = ROM.read_bytes()
        slot = rom[0x150F04:0x151C20]
        for pos in (0x14E914, 0x14F550, 0x14F894, 0x14F8B4, 0x14FF60, 0x1595D0):
            self.assertEqual(
                rom[pos : pos + 8],
                bytes.fromhex(
                    "0d448e95" + ("afa40018" if pos == 0x1595D0 else "02002025")
                ),
            )
        text = (C / SOURCE).read_text()
        start = text.index("#define ORBIT_FIELD(")
        body = text[start : text.index("\n}", start) + 2]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">839I", code), struct.unpack(">839I", slot)
                )
            ),
            815,
        )
        replay(slot, code, body, rom)
