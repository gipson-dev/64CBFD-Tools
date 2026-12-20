"""Compare a relocated func_1509629C binary against the local US retail image.

Run from 64CBFD with python -m tools.experiments.tiled_sprite_trace candidate.bin.
The candidate is a single linked MIPS function starting at 0x1509629C.
The trace covers packet generation with a controlled texture helper. A passing
trace alone does not establish a byte match.
"""

import argparse
import hashlib
import struct
from pathlib import Path

ENTRY = 0x1509629C
LOAD_TILE = 0x15094F70
RETURN = ENTRY + 0x1000
CURSOR = 0x80100000
STACK = 0x180000
CASES = 4096
REFERENCE = "52d1f0b521794282f3675ba46290ac5692f5c8e46ce43d5cd5884b06335beb8f"


def trace(code):
    from unicorn import UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc
    from unicorn.mips_const import (
        UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0,
    )

    if not code or len(code) % 4 or len(code) > RETURN - ENTRY:
        raise ValueError("Expected one word-aligned function up to 4096 bytes")
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    tiles = []

    def load_tile(u, address, size, data):
        cursor, descriptor, index, palette = (u.reg_read(UC_MIPS_REG_A0 + j) for j in range(4))
        args = struct.unpack(">5I", u.mem_read(u.reg_read(UC_MIPS_REG_SP) + 16, 20))
        if (index, palette, args) != (0, 0, (0, 0, 0, 2, 3)) or cursor != CURSOR + 32 * len(tiles):
            raise ValueError(f"Unexpected texture call in case {case}")
        # The byte at +5 is padding. Only record initialized descriptor fields.
        tiles.append(struct.unpack(">IBxHHBB", u.mem_read(descriptor & 0x1FFFFFFF, 12)))
        u.reg_write(UC_MIPS_REG_V0, cursor + 8)
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    cpu.hook_add(UC_HOOK_CODE, load_tile, begin=LOAD_TILE, end=LOAD_TILE)
    for case in range(CASES):
        tiles.clear()
        sx = (1024, 4096, 6000, 8192)[case // 8 % 4]
        sy = (2048, 4096, 5120, 7100)[case // 32 % 4]
        x = (-17.25, 0, 32.5, 128.125)[case // 128 % 4]
        y = (-50.5, -1.25, 63.25, 140.25)[case // 512 % 4]
        width = (13, 30, 32, 65)[case // 13 % 4]
        height = (16, 17, 45, 63)[case // 23 % 4]
        args = struct.pack(">ff6i", x, y, width, height, case % 8, case % 13 - 5, case % 7 - 2, case % 4)
        cpu.mem_write(STACK + 16, args)
        cpu.mem_write(0x110000, struct.pack(">IBBHHBB", 300, 4, 0, 32, 16, 2, 1))
        cpu.mem_write(0x100000, b"Z" * 1024)
        scales = struct.unpack(">II", struct.pack(">ff", sx, sy))
        for j, value in enumerate((CURSOR, 0x80110000, *scales)):
            cpu.reg_write(UC_MIPS_REG_A0 + j, value)
        cpu.reg_write(UC_MIPS_REG_SP, STACK)
        cpu.reg_write(UC_MIPS_REG_RA, RETURN)
        cpu.emu_start(ENTRY, RETURN, count=12000)
        if cpu.reg_read(UC_MIPS_REG_PC) != RETURN or cpu.reg_read(UC_MIPS_REG_SP) != STACK:
            raise ValueError(f"Invalid return in case {case}")
        if cpu.reg_read(UC_MIPS_REG_V0) != CURSOR + 32 * len(tiles):
            raise ValueError(f"Unexpected cursor in case {case}")
        packets = cpu.mem_read(0x100000, 1024)
        record = bytearray(struct.pack("<I", len(tiles)))
        for j, tile in enumerate(tiles):
            words = struct.unpack_from(">6I", packets, j * 32 + 8)
            record.extend(struct.pack("<12I", *tile, *words))
        yield bytes(record), bytes(packets)


def check(retail, candidate):
    digest = hashlib.sha256()
    for case, (expected, actual) in enumerate(zip(trace(retail), trace(candidate), strict=True)):
        if expected != actual:
            raise ValueError(f"Tile descriptor or packet mismatch in case {case}")
        digest.update(expected[0])
    if digest.hexdigest() != REFERENCE:
        raise ValueError("Retail trace differs from the verified US fixture")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    rom = Path(__file__).resolve().parents[2] / "conker/conker.us.bin"
    retail = rom.read_bytes()[0xC374C:0xC3DE4]
    candidate = args.candidate.read_bytes()
    check(retail, candidate)
    same = sum(a == b for a, b in zip(struct.iter_unpack(">I", candidate), struct.iter_unpack(">I", retail)))
    print(f"{CASES} cases passed, {len(candidate) // 4} words, {same}/422 same-position matches")


if __name__ == "__main__":
    main()
