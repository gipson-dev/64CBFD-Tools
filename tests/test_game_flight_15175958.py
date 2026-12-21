"""Compare particle steering, spiral motion, sounds and culling with retail."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15175958
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_1A20A0.c"
NAME = "func_15175958"


def guards(raw, refs):
    w = struct.unpack(">956I", raw)
    # Direct compiled word sources for each output instruction.
    ix = (
        list(range(617))
        + [618, 617, 594, 200]
        + list(range(619, 667))
        + [200, 667, 668, 680]
    )
    ix[200] = next(i for i, x in enumerate(w) if x == 0x44808000)
    ix[538] = ix[567] = ix[620] = ix[669] = ix[200]
    ix[594] = -1
    ix[423:426] = [423, 431, 425]
    ix[431] = 424
    assert len(ix) == 673
    ix.extend(
        [
            670,
            671,
            672,
            673,
            674,
            675,
            697,
            678,
            677,
            682,
            679,
            -1,
            681,
            683,
            684,
            685,
            -1,
            687,
            688,
            689,
            690,
            -1,
            692,
            693,
            695,
            694,
            691,
        ]
    )
    ix.extend(
        [
            697,
            696,
            701,
            698,
            -1,
            700,
            702,
            703,
            704,
            -1,
            706,
            707,
            708,
            709,
            -1,
            711,
            712,
            713,
            694,
            714,
        ]
    )
    assert len(ix) == 720
    ix.extend(
        [
            715,
            722,
            723,
            717,
            718,
            719,
            720,
            721,
            725,
            724,
            726,
            727,
            728,
            729,
            730,
            731,
            739,
            740,
            732,
            733,
            734,
            735,
            736,
            -1,
            738,
        ]
    )
    ix.extend(range(741, 801))
    ix.append(716)
    ix.extend(range(801, 956))
    assert len(ix) == 961
    out = [w[i] if i >= 0 else 0 for i in ix]
    dest = {j * 4: refs[i * 4] for j, i in enumerate(ix) if i * 4 in refs}
    assert len(dest) == len(refs)

    def field(i, k, a, b):
        assert (out[i] >> k) & 31 == a, (i, k, a, b)
        out[i] += (b - a) << k

    def remap(regs, groups):
        for idx in groups:
            for k in groups[idx]:
                assert (out[idx] >> k) & 31 in regs, (idx, k, hex(out[idx]))
                field(idx, k, (out[idx] >> k) & 31, regs[(out[idx] >> k) & 31])

    field(197, 16, 5, 2)
    field(198, 21, 5, 2)
    remap(
        {14: 12, 12: 14},
        {
            274: [16],
            277: [16],
            283: [16],
            284: [6],
            287: [6, 11],
            292: [16],
            293: [6, 11],
            294: [16],
            297: [11],
            303: [11],
            306: [16],
            314: [16],
        },
    )
    remap(
        {4: 3, 3: 2, 10: 11, 11: 10},
        {
            425: [11],
            431: [16],
            432: [21, 16],
            433: [11],
            434: [21],
            435: [11],
            436: [16],
            437: [21],
            439: [16],
            440: [16],
            459: [16],
            462: [16],
            463: [11],
            464: [16],
            465: [21],
            469: [21],
        },
    )
    for i, k in [
        (538, 11),
        (567, 11),
        (620, 11),
        (623, 11),
        (626, 16),
        (631, 16),
        (647, 16),
        (669, 11),
        (676, 11),
    ]:
        field(i, k, 16, 14)
    for i, k in [(572, 16), (573, 11), (580, 11), (585, 16), (589, 11)]:
        field(i, k, 14, 12)
    field(650, 11, 11, 10)
    field(651, 16, 11, 10)
    # Split the model transition branches, sharing the flag mask at 718.
    remap(
        {10: 11, 13: 12, 9: 25, 25: 24, 14: 13, 12: 14, 24: 9, 11: 10, 5: 2},
        {
            670: [16],
            671: [21],
            674: [16],
            675: [16],
            679: [16, 21],
            680: [16, 21],
            681: [16],
            683: [21, 16],
            695: [21],
            696: [16],
            700: [16, 21],
            701: [16],
            703: [21, 16],
            715: [16, 21],
            716: [16],
            717: [16],
        },
    )
    for i in (672, 699, 719):
        field(i, 21, 5, 2)
        field(i, 16, 10, 3)
    field(720, 21, 10, 3)
    for i in [683, 703]:
        x = out[i]
        out[i] = (x & 0xFC00FFFF) | ((x >> 21 & 31) << 16) | ((x >> 16 & 31) << 21)
    for i in (593, 683, 703):
        field(i, 26, 21, 5)
    for i in (688, 693, 708, 713, 742):
        field(i, 16, 2, 0)

    def target(i, t):
        out[i] = (out[i] & 0xFFFF0000) | ((t - i - 1) & 65535)

    for i, t in [
        (22, 957),
        (57, 957),
        (135, 957),
        (199, 403),
        (537, 670),
        (566, 621),
        (593, 618),
        (608, 648),
        (618, 649),
        (671, 720),
        (678, 701),
        (698, 720),
        (718, 720),
        (720, 805),
        (742, 745),
        (799, 860),
        (803, 957),
    ]:
        target(i, t)
    for i in (683, 688, 693, 703, 708, 713):
        target(i, 718)
    remap({12: 11}, {723: [16], 724: [21, 16], 727: [16]})
    remap(
        {0: 12, 12: 0},
        {722: [16], 729: [6], 730: [16], 740: [11], 744: [16], 747: [16]},
    )
    field(736, 11, 0, 2)
    field(751, 16, 0, 2)
    field(755, 16, 0, 2)
    remap(
        {14: 13, 13: 14},
        {766: [16], 793: [21, 16], 794: [16], 795: [21], 797: [21, 16], 799: [21]},
    )
    remap(
        {24: 15, 15: 12, 9: 2},
        {830: [16], 833: [21, 16], 839: [16], 841: [21, 16], 842: [11], 843: [16]},
    )
    remap(
        {24: 12, 11: 9, 10: 24, 12: 10, 15: 14, 9: 15, 14: 11},
        {
            862: [16],
            863: [16],
            864: [16],
            865: [21, 16, 11],
            866: [21, 16],
            867: [21],
            868: [16],
            874: [11],
            876: [16],
            877: [16],
            878: [16],
            879: [16],
            882: [16],
            886: [16],
            888: [16],
            890: [16],
            891: [16],
            893: [16],
            895: [16],
            898: [16],
            899: [16],
            901: [21],
            902: [16],
            904: [16],
            907: [21, 16],
            908: [21],
        },
    )
    return out, dest


def derive(raw, refs):
    out, dest = guards(raw, refs)
    starts = [i for i in range(961) if i not in (620, 669, 684, 704, 743)]
    pending = []
    for at, v in dest.items():
        kind, symbol = v[0]
        if symbol != ".rodata":
            continue
        if kind == "R_MIPS_HI16":
            pending.append(at)
            continue
        offset = out[at // 4] & 65535
        assert 0 <= offset < 12 and len(pending) == 1
        label = f"D_{0x800a718c+offset:08X}"
        dest[pending.pop()] = [("R_MIPS_HI16", label)]
        dest[at] = [(kind, label)]
        out[at // 4] &= 0xFFFF0000
    assert not pending
    rows = []
    for i, (j, x) in enumerate(zip(starts, struct.unpack(">956I", raw))):
        before = ":".join(refs[i * 4][0]) if i * 4 in refs else "-"
        after = ":".join(dest[j * 4][0]) if j * 4 in dest else "-"
        extra = f"0x{out[j+1]:08X}" if j + 1 in (620, 669, 684, 704, 743) else ""
        if x != out[j] or before != after or extra:
            rows.append(
                f"generated_1A20A0,{NAME},0x{i*4:X},0x{x:08X},0x{out[j]:08X},{before},{after},Bind flight literals and normalize model branches delay slots and registers,{extra},,false"
            )
    return rows, out, dest


import random


def run_pair(slot, code, rom, N=4096):
    from unicorn import (
        Uc,
        UC_ARCH_MIPS,
        UC_MODE_MIPS32,
        UC_MODE_BIG_ENDIAN,
        UC_HOOK_CODE,
        mips_const as r,
    )

    owner = 0x110000
    helpers = {
        0x10000000 + ((x & 0x3FFFFFF) << 2)
        for x in struct.unpack(">961I", slot)
        if x >> 26 == 3
    }

    def vm(binary):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        for a, n in [(0, 0x200000), (0x15000000, 0x200000), (0x10000000, 0x20000)]:
            u.mem_map(a, n)
        u.mem_write(ENTRY, binary)
        at = 0x24252C + 0xA717C - 0x9DA6C
        u.mem_write(0xA717C, rom[at : at + 48])
        ev = []
        seen = set()

        def hook(u, pc, n, user):
            if pc not in helpers:
                seen.add((pc - ENTRY) // 4)
                return
            a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4)]
            s = u.reg_read(r.UC_MIPS_REG_SP)
            x, y = [
                u.reg_read(j) & 0xFFFFFFFF
                for j in (r.UC_MIPS_REG_F12, r.UC_MIPS_REG_F14)
            ]
            args = ()
            if pc in [0x1516972C, 0x1000F3D0]:
                args = (a,)
            elif pc in [0x1000F91C, 0x10010F88, 0x1510AEE0]:
                args = (a, b, c, e, *struct.unpack(">6I", u.mem_read(s + 16, 24)))
            elif pc == 0x150484A0:
                args = (x, y)
            elif pc in (0x150AD780, 0x150AD78C):
                args = (x,)
            elif pc == 0x150AD960:
                args = (a, b, c, e)
            elif pc == 0x150490A8:
                args = struct.unpack(">I4xI", u.mem_read(a, 12))
            elif pc == 0x1510F8D8:
                args = (a, b, c)
                u.mem_write(e, struct.pack(">I", 0x12000C if seed % 3 else 0))
            else:
                assert pc == 0x150ADA20, hex(pc)
            ev.append((hex(pc), *args))
            v = {
                0x150ADA20: (seed * 0x819755AB + 19 * len(ev)) & 0xFFFFFFFF,
                0x1000F3D0: seed % 2,
                0x150AD960: [3, 80, 201][seed % 3],
                0x150490A8: seed % 256,
                0x1510F8D8: 0xFFFFFFE3,
                0x1510AEE0: int((seed + len(ev)) % 3 != 0),
            }.get(pc, 0)
            u.reg_write(r.UC_MIPS_REG_V0, v)
            u.reg_write(
                r.UC_MIPS_REG_F0, 0x3F000000 if pc == 0x150AD78C else 0x3F400000
            )

        for pc in helpers:
            u.mem_write(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(binary) - 1)

        def run(i, mem):
            nonlocal seed
            seed = i
            ev.clear()
            for k, v in mem.items():
                u.mem_write(k, v)
            for reg, val in [
                (r.UC_MIPS_REG_A0, owner),
                (r.UC_MIPS_REG_RA, 0x15000040),
                (r.UC_MIPS_REG_SP, 0x180000),
                (r.UC_MIPS_REG_S0, 0x1155),
            ]:
                u.reg_write(reg, val)
            u.emu_start(ENTRY, 0x15000040, count=3000)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
                and u.reg_read(r.UC_MIPS_REG_S0) == 0x1155
            )
            return list(ev), bytes(u.mem_read(owner, 248) + u.mem_read(0xDDF60, 24))

        seed = 0
        return run, seen

    ref, seen = vm(slot)
    test, other = vm(code)

    def flip(rec):
        v = bytearray(rec)
        for a, b, step in [
            (146, 148, 2),
            (148, 164, 4),
            (164, 168, 2),
            (168, 208, 4),
            (208, 224, 2),
            (224, 236, 4),
            (238, 240, 2),
        ]:
            for k in range(a, b, step):
                v[k : k + step] = v[k : k + step][::-1]
        return v

    def words(data):
        return b"".join(data[j : j + 4][::-1] for j in range(0, len(data), 4))

    inputs = bytearray(struct.pack("<I", N))
    want = bytearray()
    calls = set()
    for i in range(N):
        rng = random.Random(i)
        pick = rng.choice
        mem = {}

        def put(p, t, *v):
            mem[p] = struct.pack(">" + t, *v)

        variant = pick([0, 2, 8, 9])
        slotid = pick([0, 1, 2, 3])
        flags = rng.randrange(256) | (512 if i % 11 == 0 else 0)
        data = bytearray(248)

        def field(k, t, *v):
            struct.pack_into(">" + t, data, k, *v)

        field(0, "B", pick([19, 0]))
        field(144, "BBhI", slotid, pick([1, 2, 3]), flags, pick([0x124000, 0x125000]))
        field(
            152,
            "3fhh",
            -3470,
            pick([-3101, 0, 50, 100]),
            3890,
            pick([0, 8, 24]),
            pick([-2, 0, 1]),
        )
        field(
            168,
            "6f",
            pick([-18, -1, 0, 1, 19]),
            pick([0, 179, 359]),
            pick([-32, 0, 1, 27]),
            pick([-1, 0, 1]),
            pick([-9, -0.5, 0, 0.2, 1, 9]),
            pick([0, 62, 200]),
        )
        field(
            208,
            "8h2f",
            -3432,
            36,
            3900,
            160,
            12,
            17,
            pick([0, 2, 96]),
            pick([-1, 0, 3, 9]),
            pick([0, 120, 330]),
            50,
        )
        field(237, "BHBB", variant, pick([0, 47]), pick([0, 2, 100, 254, 255]), i % 2)
        mem[owner] = bytes(data)
        put(0xDDE80 + 20 * variant, "5I", int(i % 43 != 0), 0x124000, 0x125000, 0, 0)
        put(0xDDF78 + 4 * variant, "I", int(i % 41 != 0))
        put(0xDDF5C, "4B", *[i % 2] * 4)
        mem[0xDDF60] = bytes(24)
        put(
            0x8D0B0 + 56 * variant,
            "4B9f",
            12,
            2,
            30,
            19,
            21,
            15,
            0,
            4,
            0,
            pick([-3, 0, 1]),
            0,
            2,
            0,
        )
        for addr, val in [
            (0xBE9E4, pick([1, 2, 4])),
            (0xBE9F0, pick([0, 6])),
            (0xC35B0, pick([0, 60])),
            (0xD2138, i % 2),
            (0xDBE3C, 0x120000),
            (0xDBE5C, 0x130000),
            (0x130004, 0xAABBCCDD),
        ]:
            put(addr, "I", val)
        put(0xC35E8, "3B", pick([15, 15, 1]), 0, pick([0, 1, 1]))
        put(0xD9B1C, "2f", 1, 2)
        put(0xD35E0, "2f", 3, 4)
        a, b = ref(i, mem), test(i, mem)
        inputs += (
            flip(data)
            + words(mem[0xDDE80 + 20 * variant])
            + words(mem[0xDDF78 + 4 * variant])
            + mem[0xDDF5C]
            + mem[0xDDF60]
        )
        cfg = mem[0x8D0B0 + 56 * variant]
        inputs += (
            cfg[:4]
            + words(cfg[4:])
            + b"".join(words(mem[x]) for x in [0xBE9E4, 0xBE9F0, 0xC35B0, 0xD2138])
            + mem[0xC35E8][::2]
        )
        want += flip(a[1])
        for pc, *args in a[0]:
            want += struct.pack("<%dI" % (1 + len(args)), int(pc, 16), *args)
        calls.update(x[0] for x in a[0])
        if a != b:
            raise AssertionError(
                (
                    i,
                    a[0],
                    b[0],
                    [(j, x, y) for j, (x, y) in enumerate(zip(a[1], b[1])) if x != y][
                        :20
                    ],
                )
            )
    assert len(calls) == 12 and len(seen) >= 935
    print(
        "cases",
        N,
        "calls",
        len(calls),
        "coverage",
        len(seen),
        "missed",
        sorted(set(range(961)) - seen)[:60],
    )
    return inputs, want


def native(text, rom, inputs, want):
    import tempfile, subprocess
    from tools.tests.test_game_projected_packet_draw import native_command

    begin = text.index("    u8 slot, state91;")
    pre = text[
        text.rindex("typedef struct {", 0, begin) : text.index("} Particle15175390;")
        + len("} Particle15175390;")
    ]
    begin = text.index("    u8 maxSpeed,")
    pre += text[
        text.rindex("typedef struct {", 0, begin) : text.index("extern f32 D_800A71AC")
    ]
    pre += (
        next(
            line
            for line in text.splitlines()
            if line.startswith("typedef Gfx *ModelRow15176B84")
        )
        + "\n"
    )
    for i in range(12):
        k = 0xA717C + 4 * i
        literal = struct.unpack_from(">f", rom, 0x24252C + k - 0x9DA6C)[0]
        pre += "f32 D_800%05X=%sf;\n" % (k, literal.hex())
    body = text[
        text.index("extern f32 D_800A717C") : text.index("/* Start a nearby particle")
    ]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "candidate.h").write_text(pre + body)
        (p / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/flight_15175958.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            args = native_command(opt) + [
                "-Wno-unused-variable",
                "-fno-strict-aliasing",
                "-fno-math-errno",
                "-Dsqrtf=__builtin_sqrtf",
                "-Dfabsf=__builtin_fabsf",
                str(p / "test.c"),
                "-o",
                str(p / "test"),
            ]
            subprocess.run(args, cwd=ROOT, check=True)
            got = subprocess.check_output([str(p / "test")], input=inputs)
            if got != want:
                raise AssertionError("particle state or helper trace differs")
            print(opt, len(got))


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
        if line.startswith("../ido/") and line.endswith(" " + SOURCE)
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "flight.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(
            args[:-3] + ["-o", str(obj), str(src)],
            cwd=C,
            check=True,
            capture_output=True,
        )
        raw, refs = payload(obj, NAME)
        pool = Path(tmp) / "pool.bin"
        subprocess.run(
            ["mips-linux-gnu-objcopy", "-O", "binary", "-j", ".rodata", obj, pool],
            check=True,
        )
        assert pool.read_bytes()[:12] == ROM.read_bytes()[0x24BC4C:0x24BC58]

    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    symbols[".rodata"] = 0x800A718C
    words = bound_blob(raw, refs, symbols, elf_order=True)
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    rows, adjusted, reloc = derive(raw, refs)

    ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
    assert [line for line in ledger if f",{NAME}," in line] == rows
    adjusted = bound_blob(
        struct.pack(">961I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x1A2E08:0x1A3D0C]
    assert struct.pack(">961I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">961I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class FlightTest(unittest.TestCase):
    def test_flight(self):
        rom = ROM.read_bytes()
        slot = rom[0x1A2E08:0x1A3D0C]
        for address in (0x1A3FA8, 0x1A4008, 0x1A4284):
            self.assertEqual(
                rom[address : address + 4],
                struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)),
            )
        text = (C / SOURCE).read_text()
        code = compile_candidate(
            text[
                text.index("extern f32 D_800A717C") : text.index(
                    "/* Start a nearby particle"
                )
            ]
        )
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">956I", code), struct.unpack(">961I", slot)
                )
            ),
            576,
        )
        inputs, want = run_pair(slot, code, rom)
        native(text, rom, inputs, want)
        for old, new in [
            ("range += 128", "range += 127"),
            ("r->fieldDE = 120", "r->fieldDE = 119"),
            ("r->model = row[2]", "r->model = row[1]"),
            ("r->fieldBC < 60", "r->fieldBC < 20"),
        ]:
            self.assertIn(old, text)
            with self.assertRaises(AssertionError):
                native(text.replace(old, new), rom, inputs, want)
