"""Exercise MPEG Layer III side information with the US bit reader and native C."""

import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "conker"
ENTRY, READ, BITS = 0x151F6FD0, 0x15001000, 0x151F8960
BASE = 0x10000
CASES = 384


def build_parser():
    from tools.experiments.game_actor_state_tick_integration import same_functions, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage = root / "conker"
        (stage / "src").mkdir(parents=True)
        (stage / "build/src").mkdir(parents=True)
        for item in (
            "include",
            "asm",
            "tools",
            "Makefile",
            "retail_layout.us.txt",
            "retail_word_patches.us.csv",
        ):
            (stage / item).symlink_to(PROJECT / item)
        for item in ("tools", "ido"):
            (root / item).symlink_to(ROOT / item)
        source = "src/game_221290.c"
        target = "build/" + source + ".o"
        (stage / source).write_bytes((PROJECT / source).read_bytes())
        result = subprocess.run(
            ["make", "--no-print-directory", target], cwd=stage, capture_output=True, text=True
        )
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        name = "func_151F6FD0"
        if name in (stage / "retail_word_patches.us.csv").read_text():
            raise AssertionError("Expected direct parser match")
        if same_functions(PROJECT / target, stage / target, (name,)) != 12:
            raise AssertionError("Unexpected neighbor count")
        elf = (PROJECT / "build/conker.us.elf").read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(stage / target, name)
        return struct.pack(">569I", *bound_blob(raw, refs, syms, elf_order=True))


def replay(rom, code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    cpu.mem_write(READ, struct.pack(">II", 0x03E00008, 0))
    cpu.mem_write(BITS, rom[0x225E10:0x225E44])
    cpu.mem_write(0xB06BC, rom[0x25517C:0x255214])

    def put(offset, value):
        cpu.mem_write(BASE + offset, struct.pack(">I", value))

    def word(offset):
        return struct.unpack(">I", cpu.mem_read(BASE + offset, 4))[0]

    def hook(u, pc, size, user):
        a, b, c, d = (u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4))
        if pc == READ:
            assert (a, b, c, d) == (123, BASE + 0x2024 + header, length, 0xFFFFFFFF)
            u.mem_write(b, bytes(payload[: length - short]))
            u.reg_write(r.UC_MIPS_REG_V0, length - short)
            reads.append(c)
        else:
            assert (a, b) == (BASE + 0x2024, BASE + 0x2064)
            widths.append(c)

    for address in (READ, BITS):
        cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)
    for i in range(CASES):
        version, mode, header = i & 1, (i >> 1) & 3, 4 + 2 * ((i >> 3) & 1)
        channels = 1 if mode == 3 else 2
        length = ((9, 17), (17, 32))[version][channels - 1]
        short = int(i // 16 % 6 == 0)
        pattern = i // 16 % 6
        payload = [
            0 if pattern == 1 else 255 if pattern == 2 else (j * 73 + 17 * i) & 255 for j in range(32)
        ]
        widths, reads = [], []
        cpu.mem_write(BASE, bytes([0xA5]) * 0x4000)
        for off, value in (
            (0, 123),
            (4, READ),
            (24, 64),
            (0x2064, header * 8),
            (0x2068, header),
            (0x3BA4, version),
            (0x3BB0, 1 + i // 2 % 14),
            (0x3BB4, (i // 16) % 3),
            (0x3BB8, (i // 32) & 1),
            (0x3BC0, mode),
        ):
            put(off, value)
        for reg, value in (
            (r.UC_MIPS_REG_SP, 0x50000),
            (r.UC_MIPS_REG_A0, BASE),
            (r.UC_MIPS_REG_RA, 0x15000000),
        ):
            cpu.reg_write(reg, value)
        cpu.emu_start(ENTRY, 0x15000000, count=5000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        assert cpu.reg_read(r.UC_MIPS_REG_SP) == 0x50000
        assert reads == [length]
        assert word(24) == 64 + (0 if short else length)
        assert sum(widths) == (0 if short else 8 * length)
        assert word(0x2064) == 8 * header + sum(widths)
        if not short:
            assert word(0x3F8C) == channels and word(0x3F90) == version + 1
            assert word(0x3BF4) == ((payload[0] << 8 | payload[1]) >> (8 - version))
        result = cpu.reg_read(r.UC_MIPS_REG_V0)
        assert result == 1 - short
        yield (
            bytes(widths)
            + struct.pack(">II", result, word(24))
            + bytes(cpu.mem_read(BASE + 0x2064, 12))
            + bytes(cpu.mem_read(BASE + 0x3BF4, 0x3A0))
        )


def native(source, rom, expected):
    body = source[
        source.index("typedef struct {\n    u8 reserved[0x2024];") : source.index("#undef SIDE_TRIPLE")
        + len("#undef SIDE_TRIPLE")
    ]
    tables = struct.unpack_from(">38i", rom, 0x25517C)
    prefix = """#include <ultra64.h>
typedef s32 (*func_151F6FD0_ReadFunc)(s32, void *, s32, s32);
s32 func_151F8960(void *, void *, s32);
"""
    for name, values in (("D_800B06BC", tables[:30]), ("D_800B0734", tables[30:])):
        prefix += "s32 " + name + "[]={" + ",".join(map(str, values)) + "};\n"
    fixture = Path(__file__).with_name("fixtures") / "mp3_side_info.c"
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / "parser.c"
        c.write_text(prefix + body + "\n" + fixture.read_text())
        for opt in ("-O0", "-O2"):
            exe = c.with_suffix("")
            subprocess.run(
                [*native_command(opt), "-fno-strict-aliasing", c, "-o", exe], cwd=ROOT, check=True
            )
            actual = subprocess.check_output([exe])
            if actual != expected:
                i = next(
                    (i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
                    min(len(actual), len(expected)),
                )
                raise AssertionError((opt, i, actual[i : i + 12], expected[i : i + 12]))


class SideInfoTest(unittest.TestCase):
    def test_parser(self):
        rom = (PROJECT / "conker.us.bin").read_bytes()
        code = build_parser()
        self.assertEqual(code, rom[0x224480:0x224D64])
        rows = list(replay(rom, code))
        self.assertEqual(len(rows), CASES)
        native((PROJECT / "src/game_221290.c").read_text(), rom, b"".join(rows))

    def test_read_size_mutation(self):
        rom = (PROJECT / "conker.us.bin").read_bytes()
        code = bytearray(rom[0x224480:0x224D64])
        code[29 * 4 + 3] = 16
        with self.assertRaises(AssertionError):
            next(replay(rom, bytes(code)))
