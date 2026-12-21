"""Verify the particle emitter, delay slots and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x1516DB90
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_19A8B0.c"
NAME = "func_1516DB90"


import hashlib


def emitter_schedule(raw, refs):
    import struct

    w = struct.unpack(">762I", raw)
    out = list(w)
    rows = []
    for start, delay in ((106, 116), (122, 145)):
        assert w[start] == 0x27B10170 and w[delay - 1] >> 16 == 0x1000
        assert all(i * 4 not in refs for i in range(start, delay + 1))
        out[start : delay - 1] = w[start + 1 : delay - 1] + (w[delay],)
        out[delay] = w[start]
        for i in range(start, delay + 1):
            if out[i] != w[i]:
                rows.append(
                    f"generated_19A8B0,func_1516DB90,0x{i * 4:X},0x{w[i]:08X},0x{out[i]:08X},-,-,Schedule packed velocity address in emitter position branch delay slot,,,false"
                )
    assert len(rows) == 33
    return rows, out, refs


def replay(code, k, coverage=None, capture=None):
    import random

    import unicorn.mips_const as r
    from unicorn import (
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
        UC_MODE_BIG_ENDIAN,
        UC_MODE_MIPS32,
        Uc,
    )

    rng = random.Random(k)
    pick = rng.choice
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    for p, n in [(0, 0x200000), (0x10000000, 0x40000), (0x15000000, 0x200000)]:
        u.mem_map(p, n)
    start = ENTRY
    put = u.mem_write
    put(start, code)

    def w(p, f, *args):
        put(p & 0x1FFFFFFF, struct.pack(">" + f, *args))
        if capture is not None:
            buf = struct.pack("<" + f, *args)
            capture.extend(struct.pack("<II", p, len(buf)) + buf + bytes(-len(buf) % 4))

    def rd(p, n=4):
        return bytes(u.mem_read(p & 0x1FFFFFFF, n))

    def word(p):
        return int.from_bytes(rd(p), "big")

    def reg(i):
        return u.reg_read(i) & 0xFFFFFFFF

    def ret(x):
        u.reg_write(r.UC_MIPS_REG_V0, x)

    def fl(x):
        u.reg_write(r.UC_MIPS_REG_F0, int.from_bytes(struct.pack(">f", x), "big"))

    q = 0x20000
    actor = 0x800CC2D0 + 812
    mode = k % 8
    flags = (k // 8) & 15
    if mode in (1, 2):
        flags |= 16 if mode == 1 else 32
    if mode in (3, 4, 5):
        flags |= 128
    attached = mode in (3, 4, 5, 6)
    x, y, z = (1 if attached else -35), 123, -12
    if mode in (1, 2):
        x, y = 3, 0x100
        w(0x30100, "3h" if mode == 1 else "3f", -15, 99, 24)
    w(
        q,
        "BB10xBB7h h3H",
        pick([17, 102]),
        5,
        7,
        0,
        x,
        y,
        z,
        32,
        28,
        pick([0, 12]),
        pick([0, 18]),
        -20,
        pick([0, 16]),
        pick([1, 2, 21, 65535]),
        flags,
    )
    w(q + 36, "24B", *[pick([0, 2, 190, 255]) for _ in range(24)])
    w(
        q + 60,
        "13B",
        200,
        pick([0, 19]),
        pick([0, 15]),
        1 if attached else 255,
        3,
        pick([0, 1, 2, 6]),
        pick([0, 0, 1, 6]),
        pick([0, 0, 3, 150, 255]),
        pick([0, 1, 2, 3]),
        5,
        12,
        2,
        1,
    )
    w(actor + 60, "f", -1.5)
    w(actor + 118, "H", 81)
    w(actor + 468, "I", 0 if mode == 5 else 0x31000)
    w(0x800A6E30 + 14, "7h", -20, 14, -7, 25, -42, 8, pick([0, 7]))
    w(0x800BE9E4, "I", pick([1, 2, 3]))
    capture = None
    events = []
    draws = 0

    def hook(cpu, pc, size, data):
        nonlocal draws
        a, b, c, e = [reg(r.UC_MIPS_REG_A0 + i) for i in range(4)]

        sp = reg(r.UC_MIPS_REG_SP)

        def args(n):
            return tuple(word(sp + i * 4) for i in range(4, n))

        def event(*vals):
            events.append((pc, *vals))

        if pc == 0x1516972C:
            event(a)
        elif pc == 0x150A7960:
            event(a, b, c, e)
            for p, v in zip(args(7), [b, c, e]):
                w(p, "I", v)
        elif pc == 0x150ADA20:
            draws += 1
            v = (k * 19173 + draws * 713537) & 0xFFFFFFFF
            event(v)
            ret(v)
        elif pc in (0x150489B0, 0x15048A40):
            event(a)
            fl(0.5 if pc == 0x150489B0 else -0.75)
        elif pc == 0x15170034:
            event(a)
            for p, v in zip([b, c, e], [-0.5, 0.25, 0.75]):
                w(p, "f", v)
        elif pc == 0x1516D4E8:
            values = [a, b, c, e, *args(31)]
            for i in [0, 1, 2, 23, 24, 26]:
                values[i] = ((values[i] + 32768) % 65536 - 32768) & 0xFFFFFFFF
            event(*values)
        else:
            raise ValueError(pc)

    for pc in (
        0x1516972C,
        0x150A7960,
        0x150ADA20,
        0x150489B0,
        0x15048A40,
        0x15170034,
        0x1516D4E8,
    ):
        w(pc, "II", 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - start) // 4),
            begin=start,
            end=start + len(code) - 4,
        )
    u.reg_write(r.UC_MIPS_REG_A0, q)
    u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
    u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
    u.emu_start(start, 0x15000040, count=20000)
    assert reg(r.UC_MIPS_REG_PC) == 0x15000040 and reg(r.UC_MIPS_REG_SP) == 0x180000
    return events, rd(q, 76)


def expected(slot, k, cases):
    events, obj = replay(slot, k, capture=cases)
    cases.extend(bytes(4))
    out = bytearray()
    for ev in events:
        out.extend(struct.pack("<" + "I" * len(ev), *ev))
    obj = bytearray(obj)
    for i in range(14, 36, 2):
        obj[i : i + 2] = obj[i : i + 2][::-1]
    return out + obj


def native(slot, body):
    total = 512
    cases = bytearray(struct.pack("<I", total))
    want = [expected(slot, k, cases) for k in range(total)]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "candidate.h").write_bytes(body.encode())
        (t / "cases.bin").write_bytes(cases)
        (t / "test.c").write_bytes(
            (
                Path(__file__).parent / "fixtures/particle_emitter_1516db90.c"
            ).read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.arena=0x20000,--section-start=.globals=0x800a0000",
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
            ("self->speed << 4", "self->speed << 3"),
            ("life > 0", "life > 1"),
            ("xHi = 255", "xHi = 254"),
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
        if line.startswith("../ido/") and line.endswith(" " + SOURCE)
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "emitter.c"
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
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rows, adjusted, reloc = emitter_schedule(raw, refs)

        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">762I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x19B040:0x19BC28]
        assert struct.pack(">762I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">762I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class ParticleEmitter(unittest.TestCase):
    def test_replay(self):
        rom = ROM.read_bytes()
        slot = rom[0x19B040:0x19BC28]
        for offset in [0x2302DC, 0x231420]:
            self.assertEqual(struct.unpack_from(">I", rom, offset)[0], ENTRY)
        text = (C / SOURCE).read_text()
        start = text.rindex("typedef struct {", 0, text.index("} ParticleEmitter1516;"))
        body = text[
            start : text.index("#undef EMITTER_LO", start) + len("#undef EMITTER_LO")
        ]
        code = compile_candidate(body)
        header = "extern s32 D_800BE9E4; void func_1516972C(struct102 *); s32 func_150ADA20(void); f32 func_150489B0(u8); f32 func_15048A40(u8);\n"
        header += (
            text[
                text.index("void func_1516D4E8(") : text.index(
                    " {", text.index("void func_1516D4E8(")
                )
            ]
            + ";\n"
        )
        native(slot, header + body)
        coverage = set()
        calls = 0
        for k in range(1024):
            a = replay(slot, k, coverage)
            b = replay(code, k)
            self.assertEqual(a, b, k)
            calls += len(a[0])
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">762I", code), struct.unpack(">762I", slot)
                )
            ),
            729,
        )
        self.assertEqual((calls, len(coverage)), (8031, 733))
