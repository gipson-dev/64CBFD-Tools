"""Verify aim camera input, sound callbacks, zoom and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15126378
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game_14FF90.c"
NAME = "func_15126378"


def guards(raw, refs):
    w = struct.unpack(">1130I", raw)
    out = list(w)
    dest = refs.copy()

    def field(i, shift, before, after):
        assert (out[i] >> shift) & 31 == before, (i, shift, before, after)
        out[i] += (after - before) << shift

    def target(i, j):
        out[i] = (out[i] & 0xFFFF0000) | ((j - i - 1) & 65535)

    # The actor and its one-based slot exchange v0/v1 until the entry gate.
    for i in (55, 58, 75):
        field(i, 16, 3, 2)
    for i in (60, 118, 124, 131):
        field(i, 21, 3, 2)
    for i in (60, 62, 63, 65, 67, 69, 76, 78, 81, 84, 87, 88):
        field(i, 16, 2, 3)
    for i in (61, 77, 79, 82, 85, 88, 116):
        field(i, 21, 2, 3)
    # Fold the out-of-line status return into the likely exit branch.
    # The taken delay slot restores ra. Fallthrough loads the input once.
    assert w[524] == w[527] and w[525] >> 16 == 0x1000 and w[523] >> 26 == 20
    out[517], out[518] = w[518], w[517]
    out[520], out[523] = w[526], w[520]
    out[524] = w[523] ^ (1 << 26)
    field(524, 21, 4, 2)
    target(524, 1126)
    out[525] = w[1125]
    out[526:616] = w[527:617]
    dest = {at - 4 if 527 * 4 <= at < 617 * 4 else at: v for at, v in refs.items()}
    target(605, 1125)
    # Retail fetches the button word before the other two independent
    # stack loads and masks it before clamping zoom. The lower bound
    # branch still joins the first button test after this rotation.
    assert [out[i] for i in (546, 548, 549, 569)] == [
        0x8FA800CC, 0x8FA900B4, 0x8FAB0098, 0x316D0010,
    ]
    out[546], out[548], out[549] = out[549], out[546], out[548]
    out[551:570] = [out[569], *out[551:569]]
    target(556, 570)
    for i in (545, 557):
        field(i, 11, 12, 14)
    field(552, 16, 12, 14)
    field(577, 16, 3, 2)
    for i in (579, 581, 584, 589, 592):
        field(i, 21, 3, 2)
    # Both sensitivity paths load the same controller. Spill zoom on each
    # sign edge instead. Leave the load/convert latency slots neutral.
    assert w[618] == w[623] and w[639] >> 26 == 1
    # IDO loads Y before X. Follow X through f6 and f14, Y through
    # f4 and f12, then place each input on its retail sign path.
    order = [
        617,
        627,
        619,
        620,
        621,
        622,
        646,
        627,
        624,
        631,
        634,
        639,
        642,
        641,
        618,
        643,
        623,
        625,
        637,
        626,
        628,
        629,
        645,
        630,
        633,
        647,
        632,
        636,
        638,
        646,
        644,
        635,
        648,
    ]
    out[616:649] = [w[j] for j in order]
    target(616, 624)
    target(627, 631)
    field(627, 16, 3, 1)
    target(629, 633)
    for i in (613, 619):
        field(i, 11, 2, 12)
    for i in (615, 621):
        field(i, 11, 16, 18)
    for i in (625, 639):
        field(i, 16, 3 if i == 625 else 4, 4 if i == 625 else 5)
    for i in (626, 642):
        field(i, 16, 3 if i == 626 else 4, 4 if i == 626 else 5)
    field(627, 21, 3, 4)
    field(651, 21, 4, 5)
    for i in (628, 631, 638, 654, 655, 657):
        field(i, 16, 2, 3)

    # Rescheduled floating-point inputs for the signed quadratic response.
    def fp(i, *pairs):
        for shift, x, y in pairs:
            field(i, shift, x, y)

    fp(624, (6, 8, 4), (11, 16, 18), (16, 2, 12))
    fp(626, (11, 6, 8))
    fp(633, (16, 4, 6))
    fp(634, (6, 14, 2), (11, 6, 8))
    fp(636, (6, 6, 10), (11, 8, 4), (16, 4, 6))
    fp(637, (11, 8, 4))
    fp(638, (11, 8, 6))
    fp(640, (6, 10, 8), (11, 6, 10), (16, 2, 12))
    fp(641, (11, 8, 6))
    fp(643, (11, 8, 4), (16, 10, 8))
    fp(644, (6, 18, 16))
    fp(642, (11, 4, 6))
    fp(646, (11, 14, 2), (16, 14, 2))
    fp(647, (6, 12, 0), (11, 4, 6))
    fp(648, (6, 6, 8), (16, 18, 16))
    fp(650, (16, 6, 8))
    fp(656, (6, 10, 8), (11, 12, 0), (16, 12, 0))
    fp(657, (11, 8, 4))
    fp(659, (6, 4, 10), (11, 8, 4))
    fp(660, (11, 10, 8), (16, 18, 16))
    fp(662, (11, 4, 10))

    def rename(i, mapping):
        op = out[i] >> 26
        if op in (49, 57):
            shifts = [16]
        elif op == 17 and (out[i] >> 21) & 31 == 4:
            shifts = [11]
        elif op == 17 and (out[i] >> 21) & 31 == 16:
            shifts = [6, 11, 16]
        else:
            return
        for s in shifts:
            x = (out[i] >> s) & 31
            if x in mapping:
                field(i, s, x, mapping[x])

    for i in range(663, 714):
        rename(i, {8: 4, 10: 8})
    for i in range(714, 1125):
        rename(i, {4: 10, 8: 4, 10: 8})
    field(1053, 16, 3, 2)
    for i in (1064, 1066, 1068):
        field(i, 21, 3, 2)
    for i in (170, 195, 226, 414, 538, 609, 611, 724, 1043, 1075):
        out[i] += 8
    for i in (721, 728, 800, 820):
        out[i] += 16
    pending = []
    next_offset = 0
    for at, v in sorted(dest.items()):
        kind, symbol = v[0]
        if symbol != ".rodata":
            continue
        if kind == "R_MIPS_HI16":
            pending.append(at)
            continue
        offset = out[at // 4] & 65535
        assert offset == next_offset and len(pending) == 1
        next_offset += 4
        label = f"D_{0x800a3558+offset:08X}"
        dest[pending.pop()] = [("R_MIPS_HI16", label)]
        dest[at] = [(kind, label)]
        out[at // 4] &= 0xFFFF0000
    assert not pending and next_offset == 40
    return out, dict(sorted(dest.items()))


def ledger_rows(raw, refs, out, dest):
    rows = []
    for i, x in enumerate(struct.unpack(">1130I", raw)):
        before = ":".join(refs[i * 4][0]) if i * 4 in refs else "-"
        after = ":".join(dest[i * 4][0]) if i * 4 in dest else "-"
        if x != out[i] or before != after:
            rows.append(
                f"game_14FF90,{NAME},0x{i*4:X},0x{x:08X},0x{out[i]:08X},{before},{after},Bind aiming camera literals and normalize register allocation and branch delays,,,false"
            )
    return rows


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/aim_camera_15126378.c").read_bytes()
        )
        for opt in ["-O0", "-O2", "-O3"]:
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
            ("!= 0x76", "== 0x76"),
            ("dx *= 0.25f", "dx *= 0.5f"),
            ("71.0f * zoom", "72.0f * zoom"),
        ]:
            assert old in body
            (t / "candidate.h").write_text(body.replace(old, new))
            subprocess.run(cmd, cwd=ROOT, check=True)
            assert subprocess.check_output([str(t / "test")]) != want, old


def little(data):
    cam, actor, state, linked, controls = data

    def swap(b, words, halves):
        q = bytearray(b)
        for n, offsets in [(4, words), (2, halves)]:
            for at in offsets:
                q[at : at + n] = q[at : at + n][::-1]
        return q

    c = swap(
        cam,
        [
            0x5F0,
            *range(0x19C, 0x1AC, 4),
            *range(0x2A4, 0x2B0, 4),
            *range(0x2BC, 0x2C8, 4),
            *range(0x2F8, 0x304, 4),
        ],
        [0x36A, 0x73C],
    )
    c[0x36C:0x370] = bytes(4)
    c[0x3D0:0x3D8] = bytes(8)

    def obj(b):
        return swap(b, [0x14, 0x18, 0x1C, 0x28, 0x40], [0x84, 0x2E4])

    return (
        c
        + obj(actor)
        + swap(state, range(0x130, 0x194, 4), [0x114])
        + obj(linked)
        + swap(controls, [], [0])
    )


def replay(slot, candidate, body, rom, syms):
    gold = struct.unpack(">1130I", slot)
    from unicorn import (
        Uc,
        UC_MODE_MIPS32,
        UC_MODE_BIG_ENDIAN,
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
    )
    from unicorn import mips_const as rgs
    import random

    sites = set()

    def runner(code):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        pc = 0x15126378
        out = 0x151FFFF0
        u.mem_map(0, 0x800000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_map(0x10000000, 0x20000)
        u.mem_write(pc, code)
        u.mem_write(
            0xA3558,
            rom[0x24252C + 0xA3558 - 0x9DA6C : 0x24252C + 0xA3558 - 0x9DA6C + 40],
        )
        u.reg_write(
            rgs.UC_MIPS_REG_CP0_STATUS,
            u.reg_read(rgs.UC_MIPS_REG_CP0_STATUS) | 0x20000000,
        )

        def write(a, fmt, *v):
            u.mem_write(a & 0x1FFFFFFF, struct.pack(">" + fmt, *v))

        cam = 0x80200000
        actor = 0x80201000
        state = 0x80202000
        ctrl = 0x80203000
        write(syms["D_800BE628"], "I", 0x80204000)
        write(0x8020406C, "ff", 90.0, 1.0)
        write(cam + 0x3D0, "II", actor, state)
        write(cam + 0x36C, "I", ctrl)
        read = lambda a, n: bytes(u.mem_read(a & 0x1FFFFFFF, n))
        reg = u.reg_read
        traces = []
        hooks = {}

        def hook(uc, addr, size, data):
            if code == slot:
                sites.add((reg(rgs.UC_MIPS_REG_RA) - pc - 8) // 4)
            n = hooks[addr]
            args = [reg(rgs.UC_MIPS_REG_A0 + j) for j in range(4)] + list(
                struct.unpack(">8I", read(reg(rgs.UC_MIPS_REG_SP) + 16, 32))
            )
            if n in ("sinf", "cosf"):
                traces.append((n, reg(rgs.UC_MIPS_REG_F12)))
                u.reg_write(
                    rgs.UC_MIPS_REG_F0, 0x3F000000 if n == "sinf" else 0xBF400000
                )
            elif n == "15048758":
                traces.append((n, read(args[0], 4)))
                write(args[0], "f", struct.unpack(">f", read(args[0], 4))[0] + 2.0)
            else:
                traces.append((n, *args[: counts[n]]))
                if n == "1512623C":
                    for ptr, v in zip(args[3:6], [5.0, -10.0, 123.0]):
                        write(ptr, "f", v)
                if n == "15049688":
                    write(args[0], "I", args[1])
                    write(args[2], "f", 0.125)
            u.reg_write(rgs.UC_MIPS_REG_PC, reg(rgs.UC_MIPS_REG_RA))

        counts = dict(
            zip(
                "151239CC 151C9BA0 1512623C 1510B32C 150627D4 1000FA64 15127EB8 15049688 15048F90 1510B128".split(),
                [2, 2, 7, 4, 1, 12, 1, 6, 3, 5],
            )
        )
        for n in [*counts, "sinf", "cosf", "15048758"]:
            addr = syms[n if n.endswith("f") else "func_" + n]
            hooks[addr] = n
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        def run(t):
            traces.clear()
            (
                mode,
                kind,
                flags,
                stick,
                status,
                force,
                linked,
                stun,
                first,
                second,
                bit,
                enabled,
                cancel,
                zoom,
                pitch,
                slotid,
                last,
            ) = t
            rng = random.Random(hash(tuple(t)))
            height = rng.choice([43.0, 92.0, 65.25])
            width = rng.choice([9.0, 52.0, 105.0, 144.5])
            stick = rng.randrange(65536)
            for ptr in [cam, actor, state, syms["D_800CC2D0"]]:
                u.mem_write(ptr & 0xFFFFFF, bytes(0x900 if ptr == cam else 0x32C))
            write(cam + 0x3D0, "II", actor, state)
            write(cam + 0x36C, "I", ctrl)
            write(cam + 0x23D, "B", slotid)
            write(cam + 0x19C, "ffff", zoom, zoom * 0.75, zoom, zoom * 0.75)
            write(state + 0x174, "ff", rng.uniform(-180, 180), pitch)
            write(state + 0x184, "f", zoom)
            write(state + 0x190, "I", last)
            write(state + 0x1AC, "B", cancel)
            write(actor + 0x1CA, "B", enabled)
            write(state + 0x114, "h", rng.randint(-300, 300))
            write(0x8020406C + slotid * 384, "ff", width, height)
            write(0x80204084 + slotid * 384, "f", 0.0)
            write(syms["D_800DBFF4"] + slotid, "B", 0)
            write(cam + 0x23E, "B", mode)
            write(cam + 0x36A, "H", 1)
            write(cam + 0x73C, "H", 7)
            write(cam + 0x5F0, "I", bit)
            write(actor + 0x84, "H", kind)
            write(actor + 0x65, "B", linked)
            write(actor + 0x104, "B", stun)
            write(state + 0x11A, "B", force)
            write(state + 0x194, "5B", 0, 0, 0, status, 3)
            write(ctrl, "HH", flags, stick)
            for p, v, h in [(actor, first, 125.0), (syms["D_800CC2D0"], second, 213.0)]:
                write(p + 0x28, "f", v)
                write(p + 0x40, "f", h)
                write(p + 0x2E4, "h", -27)
            for k, v in [
                (rgs.UC_MIPS_REG_A0, cam),
                (rgs.UC_MIPS_REG_RA, out),
                (rgs.UC_MIPS_REG_SP, 0x80600000),
            ]:
                u.reg_write(k, v)
            if code == slot and i < 1024:
                inputs.extend(
                    little(
                        [
                            read(cam, 0x900),
                            read(actor, 812),
                            read(state, 812),
                            read(syms["D_800CC2D0"], 812),
                            read(ctrl, 4),
                        ]
                    )
                    + struct.pack("<ff", width, height)
                )
            u.emu_start(pc, out, count=1800)
            assert reg(rgs.UC_MIPS_REG_PC) == out
            return (
                reg(rgs.UC_MIPS_REG_V0),
                tuple(traces),
                read(cam, 0x900),
                read(actor, 812),
                read(state, 812),
                read(syms["D_800CC2D0"], 812),
                read(ctrl, 4),
                read(0x80204084 + slotid * 384, 4),
                read(syms["D_800DBFF4"] + slotid, 1),
            )

        return run

    retail = runner(slot)
    probe = runner(candidate)
    r = random.Random(2158)
    from collections import Counter

    stats = Counter()
    inputs = bytearray(struct.pack("<I", 1024))
    want = bytearray()
    names = "sinf cosf 15048758 151239CC 151C9BA0 1512623C 1510B32C 150627D4 1000FA64 15127EB8 15049688 15048F90 1510B128".split()
    for i in range(16384):
        t = [
            r.choice(x)
            for x in [
                [12, 27, 31, 41, 35, 36, 22, 24, 65, 20, 63, 1, 0],
                [118, 19],
                [0, 16, 16, 20, 24, 28],
                [0, 1, 256, 0x7F80, 0x846A, 0xA711],
                [0, 0, 0, 1, 2, 2, 2, 255],
                [0, 2, 2],
                [0, 1],
                [0, 0, 0, 1],
                [0.0, 0.5, 2.0],
                [-0.4, 1.0],
                [0, 4, 16],
                [0, 1, 1, 1],
                [0, 0, 0, 0, 1],
                [-100.0, -27.0, 0.0, 3.0],
                [5.0, -99.0, 125.0],
                [0, 1, 2, 3],
                [12, 27, 31, 41, 35],
            ]
        ]
        a = retail(t)
        b = probe(t)
        if a != b:
            print(i, t, a[0], b[0])
            print([(x, y) for x, y in zip(a[1], b[1]) if x != y][:3])
            print(
                [
                    (j, k, x, y)
                    for j in range(2, len(a))
                    for k, (x, y) in enumerate(zip(a[j], b[j]))
                    if x != y
                ][:18]
            )
            raise AssertionError
        if i < 1024:
            want.extend(struct.pack("<I", a[0]))
            for label, *args in a[1]:
                want.extend(struct.pack("<I", names.index(label) + 1))
                for x in args:
                    want.extend(
                        x[::-1] if isinstance(x, bytes) else struct.pack("<I", x)
                    )
            want.extend(little(a[2:7]) + a[7][::-1] + a[8])
        stats.update(x[0] for x in a[1])
    else:
        print("PASS", i + 1, stats, sorted(sites))
        assert sites == {j for j, x in enumerate(gold) if x >> 26 == 3}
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
        if line.startswith("../ido/") and f" -o build/{SOURCE}.o.compact " in line
    ]
    assert args[-1] == SOURCE and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "aim.o"
        subprocess.run(
            [*args[:-2], obj, SOURCE], cwd=C, check=True, capture_output=True
        )
        raw, refs = payload(obj, NAME)
        pool = Path(tmp) / "pool.bin"
        subprocess.run(
            ["mips-linux-gnu-objcopy", "-O", "binary", "-j", ".rodata", obj, pool],
            check=True,
        )
        at = 0x24252C + 0xA3558 - 0x9DA6C
        assert pool.read_bytes()[:40] == ROM.read_bytes()[at : at + 40]

    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    symbols[".rodata"] = 0x800A3558
    words = bound_blob(raw, refs, symbols, elf_order=True)
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    adjusted, reloc = guards(raw, refs)
    rows = ledger_rows(raw, refs, adjusted, reloc)

    ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
    assert [line for line in ledger if f",{NAME}," in line] == rows
    adjusted = bound_blob(
        struct.pack(">1130I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x153828:0x1549D0]
    assert struct.pack(">1130I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">1130I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class AimCamera(unittest.TestCase):
    def test_aim_camera(self):
        from tools.experiments.game_actor_state_tick_integration import symbol_rows

        rom = ROM.read_bytes()
        slot = rom[0x153828:0x1549D0]
        self.assertEqual(
            rom[0x155AF8:0x155B0C],
            bytes.fromhex("0d4498de0200202550400006000010250d44a131"),
        )
        text = (C / SOURCE).read_text()
        start = text.index("void func_151C9BA0(struct108 *, s32);")
        body = text[
            start : text.index("#undef AIM_VIEW", start) + len("#undef AIM_VIEW")
        ]
        candidate = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">1130I", candidate), struct.unpack(">1130I", slot)
                )
            ),
            884,
        )
        syms = {
            n: r[1]
            for _, n, r, _ in symbol_rows((C / "build/conker.us.elf").read_bytes())
            if n
        }
        replay(slot, candidate, body, rom, syms)
