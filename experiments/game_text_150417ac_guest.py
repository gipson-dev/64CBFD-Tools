"""Differential replay for an unpadded generated_6E770 IDO object.

Run from the checkout with python -m tools.experiments.game_text_150417ac_guest OBJECT.
Requires the private US image, production ELF, Unicorn and MIPS binutils.
Uses the ROM mapper, icon metrics and cosine. The two graphics callbacks
record their inputs and advance a synthetic display list. A zeroed stack
makes an initial 0xBC repeat deterministic. This is not an exact-match gate.
"""

import argparse
import struct
import subprocess as sp
import tempfile
from pathlib import Path
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows
import random
import collections
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
from unicorn.mips_const import (
    UC_MIPS_REG_S0,
    UC_MIPS_REG_FP,
    UC_MIPS_REG_CP0_STATUS,
    UC_MIPS_REG_A0,
    UC_MIPS_REG_SP,
    UC_MIPS_REG_F12,
    UC_MIPS_REG_V0,
    UC_MIPS_REG_PC,
    UC_MIPS_REG_RA,
    UC_MIPS_REG_A1,
    UC_MIPS_REG_A2,
    UC_MIPS_REG_A3,
)


def makevm(rom, code, pool, *, capture_cosine=False):
    pc = 0x150417AC
    stop = 0x151FFFF0
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(0x150415E0, rom[0x6EA90:0x6EC5C])
    u.mem_write(0x15042C40, rom[0x700F0:0x702F0])
    u.mem_write(0x85930, rom[0x22A3F0:0x22A450])
    u.mem_write(0x98AB0, rom[0x23D570:0x23D5D0])
    u.mem_write(0x15047C00, rom[0x750B0:0x75204])
    u.mem_write(0x85EA0, rom[0x22A960:0x22A970])
    u.mem_write(0x98D70, rom[0x23D830:0x23D870])
    if pc + len(code) > 0x15042C40:
        raise ValueError("Candidate overlaps character mapper")
    u.mem_write(pc, code)
    u.mem_write(0x98B10, pool)
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def write(a, fmt, *v):
        u.mem_write(a & 0x1FFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0x1FFFFFFF, n))

    def word(a):
        return struct.unpack(">I", read(a, 4))[0]

    dl = 0x80300000
    text = 0x80200000
    view = 0x80210000
    stack = 0x80600000
    glyph = 0x80220000
    write(0x800BE628, "I", view)
    write(0x80082FA4, "I", 0)
    write(0x800BE9E4, "I", 2)
    write(0x80085990, "II", 0x80400000, glyph)
    write(0x800BE9C0, "B", 0)
    write(0x800BE9C8, "I", dl)
    write(0x800A4AC8 + 200, "II", 0x12340, 0x8000)
    for j in range(256):
        write(glyph + j * 4, "4B", 5 + j % 13, 8 + j % 6, j % 4, j % 5)
    events = []

    def hook(u, p, n, data):
        a, b, c, e = [u.reg_read(UC_MIPS_REG_A0 + k) for k in range(4)]
        sp = u.reg_read(UC_MIPS_REG_SP)
        ret = 0
        if p == 0x15042C40:
            events.append(("code", a))
            return
        if p == 0x15047C00:
            events.append(("cos", u.reg_read(UC_MIPS_REG_F12)))
            return
        if p == 0x150415E0:
            events.append(("size", a))
            return
        if p == 0x15094F70:
            events.append(
                ("load", a, b, c, read(e + 6, 5), read(e + 13, 1), read(sp + 16, 20))
            )
            ret = a + 8
        if p == 0x15095A48:
            events.append(("draw", a, read(b + 6, 5), c, e))
            ret = a + 16
        u.reg_write(UC_MIPS_REG_V0, ret)
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    for h in [0x15042C40, 0x15047C00, 0x150415E0, 0x15094F70, 0x15095A48]:
        u.hook_add(UC_HOOK_CODE, hook, begin=h, end=h)

    if capture_cosine:
        from unicorn.mips_const import UC_MIPS_REG_F0

        def cosine_return(u, p, n, data):
            events.append(("result", u.reg_read(UC_MIPS_REG_F0)))

        # Observe f0 after the return delay slot of each retail cosine call.
        for i in (247, 336):
            assert struct.unpack_from(">I", code, 4 * i)[0] == 0x0C000000 | (
                0x15047C00 >> 2 & 0x3FFFFFF
            )
            addr = pc + 4 * (i + 2)
            u.hook_add(UC_HOOK_CODE, cosine_return, begin=addr, end=addr)
    initial = u.context_save()

    def run(t):
        u.context_restore(initial)
        data, x, y, w, h, scaleX, scaleY, limit, frame, skip, alpha = t
        events.clear()
        u.mem_write((stack & 0xFFFFFF) - 512, bytes(580))
        u.mem_write(dl & 0xFFFFFF, bytes(8192))
        if data:
            u.mem_write(text & 0xFFFFFF, data)
        write(view + 0x14, "ff", w, h)
        write(view + 0x24, "4f", -8.0, 240.0, -8.0, 320.0)
        write(0x800380A0, "ff", 1.0, 1.25)
        write(0x800BEBA4, "I", limit)
        write(0x800CBD4E, "H", frame)
        write(0x800CBD50, "B", 0)
        write(0x800CBD57, "8B", 1, 2, 3, 4, 5, 6, 7, 8)
        write(0x800D2CA0, "I", skip)
        write(0x800D2DAB, "B", 0)
        write(
            stack + 16,
            "IIIIffI",
            33,
            66,
            99,
            alpha,
            scaleX,
            scaleY,
            len(data) if data is not None else 4,
        )

        def bits(f):
            return struct.unpack(">I", struct.pack(">f", f))[0]

        for k, v in [
            (UC_MIPS_REG_SP, stack),
            (UC_MIPS_REG_RA, stop),
            (UC_MIPS_REG_A0, dl),
            (UC_MIPS_REG_A1, bits(x)),
            (UC_MIPS_REG_A2, bits(y)),
            (UC_MIPS_REG_A3, text if data is not None else 0),
        ]:
            u.reg_write(k, v)
        saved = [UC_MIPS_REG_S0 + i for i in range(8)] + [UC_MIPS_REG_FP]
        for reg in saved:
            u.reg_write(reg, 0x12340000 + reg)
        u.emu_start(pc, stop, count=100000)
        assert all(u.reg_read(reg) == 0x12340000 + reg for reg in saved)
        assert (
            u.reg_read(UC_MIPS_REG_PC) == stop and u.reg_read(UC_MIPS_REG_SP) == stack
        )
        return (
            u.reg_read(UC_MIPS_REG_V0),
            tuple(events),
            read(dl, 8192),
            read(0x800CBD4E, 17),
            read(0x800D2DAB, 1),
        )

    return run


def inputs():
    r = random.Random(2159)
    pick = r.choice
    cases = [None, b"", b"A", b"AA", b" A", bytes(range(161, 188)), b"A\xbcX", b"\xbc"]
    cases.extend(bytes([i, 65]) for i in range(161, 188))
    cases.extend(
        bytes(
            pick(
                [
                    32,
                    65,
                    66,
                    67,
                    68,
                    69,
                    70,
                    81,
                    162,
                    165,
                    166,
                    167,
                    168,
                    174,
                    185,
                    187,
                    188,
                ]
            )
            for _ in range(r.randint(1, 18))
        )
        for j in range(2048)
    )
    for i, data in enumerate(cases):
        t = (
            (data, 12.25, 7.5, 1.0, 1.0, 4096.0, 4096.0, 5000, 0x1234, 0, 200)
            if i < 35
            else (
                data,
                pick([-22.25, -3.5, 0.0, 123.0, 330.0]),
                pick([-10.0, -1.5, 7.0, 258.0]),
                pick([1.0, 0.75]),
                pick([0.5, 1.0]),
                pick([4096.0, 3000.0, 6000.0]),
                pick([4096.0, 3072.0, 7000.0]),
                pick([0, 5, 20, 5000]),
                r.randrange(65536),
                pick([0, 0x80000000]),
                pick([10, 127, 255]),
            )
        )
        yield t


def check_layout(words, pool, slot, rom):
    expected = struct.unpack(">1098I", slot)
    if (
        len(words) != len(expected)
        or words[0] != expected[0]
        or words[-1] != expected[-1]
    ):
        raise ValueError("Renderer size or stack adjustment differs")

    def calls(code):
        return [(i, w) for i, w in enumerate(code) if w >> 26 == 3]

    if calls(words) != calls(expected):
        raise ValueError("Renderer call positions or destinations differ")
    if pool != rom[0x23D5D0:0x23D644]:
        raise ValueError("Renderer constants or jump table destinations differ")
    print("Layout matched", len(calls(words)), "calls and", len(pool), "pool bytes")


def qualify(obj, d, require_layout=False):
    root = Path(__file__).resolve().parents[2] / "conker"
    rom = (root / "conker.us.bin").read_bytes()
    slot = rom[0x6EC5C:0x6FD84]
    name = "func_150417AC"
    elf = (root / "build/conker.us.elf").read_bytes()
    syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
    # Compact pool starts with the preceding metrics table. Align the two
    # cosine constants and intervening 27-way table with their runtime addresses.
    syms[".rodata"] = 0x80098AC4
    raw, refs = payload(obj, name)
    # IDO can address the blue and pulse bytes separately. Only bind
    # aliases seen in this object, using the verified production array.
    symbols = {n for rows in refs.values() for _, n in rows}
    for alias, delta in (("D_800CBD59", 1), ("D_800CBD5B", 3)):
        if alias in symbols:
            base = syms["D_800CBD58"]
            if (
                base != 0x800CBD58
                or syms.setdefault(alias, base + delta) != base + delta
            ):
                raise ValueError(f"Unexpected color binding for {alias}")
    words = bound_blob(raw, refs, syms, elf_order=True)
    code = struct.pack(">%dI" % len(words), *words)
    print(
        "words",
        len(words),
        "frame",
        65536 - (words[0] & 65535),
        "direct",
        sum(x == y for x, y in zip(words, struct.unpack(">1098I", slot))),
    )
    sp.run(
        [
            "mips-linux-gnu-objcopy",
            "-O",
            "binary",
            "-j",
            ".rodata",
            obj,
            d / "pool.bin",
        ],
        check=True,
    )
    p = (d / "pool.bin").read_bytes()
    off = int(
        next(
            l.split()[1]
            for l in sp.check_output(["readelf", "-sW", obj], text=True).splitlines()
            if l.endswith(" " + name)
        ),
        16,
    )
    table = struct.unpack_from(">27I", p, 0x50)
    assert all(off <= target < off + len(code) and target % 4 == 0 for target in table)
    pool = (
        p[0x4C:0x50]
        + struct.pack(">27I", *[0x150417AC + v - off for v in table])
        + p[0xBC:0xC0]
    )
    assert pool[:4] == rom[0x23D5D0:0x23D5D4] and pool[-4:] == rom[0x23D640:0x23D644]
    if require_layout:
        check_layout(words, pool, slot, rom)
    retail = makevm(rom, slot, rom[0x23D5D0:0x23D644])
    candidate = makevm(rom, code, pool)
    failures = 0
    counts = collections.Counter()
    for i, t in enumerate(inputs()):
        a = retail(t)
        b = candidate(t)
        counts.update(e[0] for e in a[1])
        if a != b:
            failures += 1
            if failures <= 3:
                print(
                    i,
                    t,
                    a[0],
                    b[0],
                    [(k, x, y) for k, (x, y) in enumerate(zip(a[2], b[2])) if x != y][
                        :7
                    ],
                    [(x, y) for x, y in zip(a[1], b[1]) if x != y][:1],
                    a[3:],
                    b[3:],
                )
    print("failures", failures, "of", i + 1, counts)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("object", type=Path)
    parser.add_argument(
        "--require-layout",
        action="store_true",
        help="Check frame, length, calls and relocated jump table before replay",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        qualify(args.object, Path(directory), args.require_layout)
