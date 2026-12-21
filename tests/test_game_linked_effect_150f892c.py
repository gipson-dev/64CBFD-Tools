"""Compare linked record transitions, sound and effect packets with retail."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x150F892C
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_124920.c"
NAME = "func_150F892C"


def guards(raw, refs):
    w = struct.unpack(">888I", raw)
    extra = {220, 341, 516, 737, 866}
    starts = [i for i in range(893) if i not in extra]
    out = [None] * 893
    dest = {starts[i // 4] * 4: v for i, v in refs.items()}
    for i, x in zip(starts, w):
        out[i] = x

    def swap(i, j):
        out[i], out[j] = out[j], out[i]
        a, b = dest.pop(i * 4, None), dest.pop(j * 4, None)
        if a:
            dest[j * 4] = a
        if b:
            dest[i * 4] = b

    def field(i, shift, old, new):
        assert out[i] >> shift & 31 == old, i
        out[i] += (new - old) << shift

    # Actor scan and independent pulse stores.
    swap(18, 19)
    for i, k in [(21, 11), (26, 16), (26, 21), (36, 21)]:
        field(i, k, 17, 3)
    for i, k, r in [
        (22, 16, 5),
        (23, 16, 4),
        (24, 16, 3),
        (27, 21, 3),
        (30, 21, 4),
        (36, 16, 5),
    ]:
        field(i, k, r, r + 1)
    swap(394, 396)
    # Register copies at the three side-selection joins.
    for dst, r, first, last in [
        (220, 18, 213, 219),
        (341, 23, 305, 306),
        (758, 23, 747, 752),
    ]:
        for i in (first, last):
            field(i, 16, r, 2)
        if dst == 758:
            out[737] = out[758]
        out[dst] = (2 << 21) | (r << 11) | 0x25
    # Same join branch on both particle paths.
    out[516] = 0x10000001
    out[866] = out[863]
    for i, delta in [
        (38, 5),
        (210, 1),
        (296, 1),
        (508, 1),
        (514, 1),
        (744, 1),
        (873, -1),
    ]:
        out[i] += delta
    # Particle packet initialization and spilled side.
    field(484, 16, 8, 10)
    swap(489, 492)
    field(489, 16, 10, 8)
    field(492, 16, 8, 10)
    field(492, 21, 8, 10)
    swap(519, 523)
    field(519, 16, 8, 10)
    field(523, 16, 10, 8)
    field(511, 11, 16, 18)
    field(544, 11, 18, 16)
    field(578, 16, 16, 18)
    field(580, 16, 18, 16)
    for i in [579, 592]:
        out[i] -= 468 - 156
    # Regroup flags | flipX | flipY.
    field(652, 11, 16, 17)
    field(654, 16, 16, 17)
    field(661, 16, 2, 16)
    field(662, 11, 2, 16)
    field(663, 21, 25, 16)
    field(663, 16, 2, 17)
    field(664, 21, 9, 25)
    field(664, 16, 16, 9)
    # Final two vectors and saved floating-point random samples.

    for i in (733, 734, 737, 784, 786, 787, 790, 794):
        out[i] -= 12
    for i, k, r, s in [
        (818, 6, 20, 22),
        (820, 6, 22, 20),
        (832, 11, 20, 22),
        (835, 11, 22, 20),
    ]:
        field(i, k, r, s)
    return starts, out, dict(sorted(dest.items()))


def derive(raw, refs):
    starts, out, dest = guards(raw, refs)
    pending = []
    for at, v in dest.items():
        kind, symbol = v[0]
        if symbol != ".rodata":
            continue
        if kind == "R_MIPS_HI16":
            pending.append(at)
            continue
        offset = (out[at // 4] & 65535) - 24
        assert 0 <= offset < 76 and len(pending) == 1
        label = f"D_{0x800a1c70+offset:08X}"
        dest[pending.pop()] = [("R_MIPS_HI16", label)]
        dest[at] = [(kind, label)]
        out[at // 4] &= 0xFFFF0000
    assert not pending
    rows = []
    for i, (j, x) in enumerate(zip(starts, struct.unpack(">888I", raw))):
        before = ":".join(refs[i * 4][0]) if i * 4 in refs else "-"
        after = ":".join(dest[j * 4][0]) if j * 4 in dest else "-"
        extra = f"0x{out[j+1]:08X}" if j + 1 in (220, 341, 516, 737, 866) else ""
        if x != out[j] or before != after or extra:
            rows.append(
                f"generated_124920,{NAME},0x{i*4:X},0x{x:08X},0x{out[j]:08X},{before},{after},Bind linked effect literals and normalize register allocation and scheduling,{extra},,false"
            )
    return rows, out, dest


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        text = (C / SOURCE).read_text()
        prefix = text[
            text.index(
                "typedef struct { f32 x, y, z; } OwnerEffectVector"
            ) : text.index("void *func_1513264C")
        ]
        prefix += text[
            text.index("void *func_1513264C") : text.index(
                ";", text.index("void *func_1513264C")
            )
            + 1
        ]
        prefix += text[
            text.index("typedef struct {\n    s32 reference;") : text.index(
                "} LinkedRecordGroup124920;"
            )
            + 26
        ]
        body = prefix + body
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/linked_effect_150f892c.c").read_bytes()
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
            ("0x1EB", "0x1EA"),
            ("% 126", "% 125"),
            ("0x98", "0x97"),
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

    helpers = [
        0x150ADA20,
        0x150ADA68,
        0x10010F88,
        0x15164F0C,
        0x151D8868,
        0x15143874,
        0x151C329C,
        0x15143794,
        0x1513264C,
        0x15130280,
        0x151DB5D0,
    ]
    owner = 0x110000
    records = 0x120000
    actors = 0xCC2D0

    def vm(binary):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        for addr, size in [
            (0, 0x200000),
            (0x15000000, 0x200000),
            (0x10000000, 0x20000),
        ]:
            u.mem_map(addr, size)
        u.mem_write(ENTRY, binary)
        u.mem_write(0xA1C70, rom[0x246730:0x24677C])
        u.mem_write(0xA5480, struct.pack(">3f", 1, -2, 3))
        events = []
        seen = set()
        hits = set()

        def hook(u, pc, n, user):
            if pc not in helpers:
                seen.add(pc)
                return
            id = helpers.index(pc) + 1
            hits.add(id)
            events.append(id)
            a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4)]
            stack = struct.unpack(
                ">10I", u.mem_read(u.reg_read(r.UC_MIPS_REG_SP) + 16, 40)
            )

            def emit(p, fmt):
                events.extend(
                    struct.unpack(">" + fmt, u.mem_read(p, struct.calcsize(">" + fmt)))
                )

            if id == 1:
                u.reg_write(
                    r.UC_MIPS_REG_V0,
                    ((scenario + len(events)) * 2654435761) & 0xFFFFFFFF,
                )
            elif id == 2:
                u.reg_write(
                    r.UC_MIPS_REG_F0,
                    [0, 0x3E800000, 0x3F000000, 0x3F400000][
                        (scenario + len(events)) % 4
                    ],
                )
            elif id == 3:
                events.extend([a, b, c, e, *stack[:6]])
            elif id == 4:
                events.extend([a, b, c, e, stack[0]])
            elif id == 5:
                events.extend([b, c, e])
                emit(a, "B x H 3B")
            elif id == 6:
                events.extend([a, b])
                u.mem_write(c, struct.pack(">f", 12))
                u.mem_write(e, struct.pack(">f", -24))
            elif id == 7:
                events.extend([b, c])
                emit(a, "3I")
            elif id == 8:
                events.extend([a, b, c])
                u.mem_write(e, struct.pack(">3f", 7, 8, 9))
            elif id == 9:
                events.extend([b, c, e, *stack[:3]])
                emit(a, "21I 2H B 3x I 9B x B x I B x 2H 2x I")
            elif id == 10:
                events.extend([b, c, e, *stack[:2]])
                emit(a, "2I 2H 2I 8B x B 3H 15I 7B x H 2x I")
            else:
                events.extend([a, e, *stack])
                emit(b, "3I")
                emit(c, "3I")

        for pc in helpers:
            u.mem_write(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(binary) - 1)

        def run(mem):
            events.clear()
            for p, v in mem.items():
                u.mem_write(p, bytes(v))
            u.reg_write(r.UC_MIPS_REG_A0, owner)
            u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
            u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, 0x15000040, count=50000)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
            )
            return u.mem_read(owner, 128), u.mem_read(records, 1024), tuple(events)

        return run, seen, hits

    retail, coverage, hits = vm(slot)
    candidate, _, _ = vm(code)
    total = 128
    inputs = bytearray(struct.pack("<I", total))
    want = bytearray()
    for scenario in range(total):
        i = scenario
        mem = {
            owner: bytearray(128),
            records: bytearray(1024),
            actors: bytearray(25 * 812),
            0xBE9E4: bytearray(4),
            0xBE9A4: bytearray(4),
        }
        fields = {p: [] for p in mem}

        def put(p, k, t, v):
            struct.pack_into(">" + t, mem[p], k, v)
            fields[p].append((k, struct.calcsize(">" + t)))

        def swap(p, data):
            buf = bytearray(data)
            for k, n in fields[p]:
                buf[k : k + n] = buf[k : k + n][::-1]
            return buf

        put(owner, 1, "B", 3)
        put(owner, 12, "B", 2)
        put(owner, 45, "B", i % 2)
        put(owner, 46, "h", [0, 1, 100, -3][i % 4])
        put(owner, 48, "B", (i // 2) % 8)
        put(owner, 100, "h", [10, 0, -1][i % 3])
        for j in range(8):
            put(owner, 52 + j * 4, "I", records + j * 128)
            for k in range(3):
                put(records, j * 128 + 16 + k * 2, "h", j * 100 - 150 + k)
            put(records, j * 128 + 110, "B", 1)
        for j in range(25):
            put(actors, j * 812 + 4, "B", 152 if j < i % 26 else 0)
            put(actors, j * 812 + 132, "H", 491 if j % 7 else 492)
            put(actors, j * 812 + 546, "B", int(j % 5 == 0))
        for j in range(4):
            put(owner, 84 + 4 * j, "f", [0, 1, 1.125, 2.25][(i // (j + 1) + j) % 4])
        for j, x in enumerate([50, 80, 16]):
            put(owner, 104 + j * 4, "f", x)
        put(0xBE9E4, 0, "i", 1 + i % 3)
        put(0xBE9A4, 0, "f", [0, 0.125, 0.25][i % 3])
        for p in mem:
            inputs.extend(swap(p, mem[p]))
        result = retail(mem)
        assert result == candidate(mem), i
        state, rec, events = result
        want.extend(swap(owner, state))
        want.extend(swap(records, rec))
        want.extend(struct.pack("<%dI" % len(events), *events))
    print("replay", len(coverage), hits, len(want))
    assert len(hits) == 11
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
        pool = Path(tmp) / "pool.bin"
        subprocess.run(
            ["mips-linux-gnu-objcopy", "-O", "binary", "-j", ".rodata", obj, pool],
            check=True,
        )
        assert pool.read_bytes()[24:100] == ROM.read_bytes()[0x246730:0x24677C]

    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY

    symbols[".rodata"] = 0x800A1C70 - 24
    words = bound_blob(raw, refs, symbols, elf_order=True)
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    rows, adjusted, reloc = derive(raw, refs)

    ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
    assert [line for line in ledger if f",{NAME}," in line] == rows
    adjusted = bound_blob(
        struct.pack(">893I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0x125DDC:0x126BD0]
    assert struct.pack(">893I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">893I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class LinkedEffect(unittest.TestCase):
    def test_effect(self):
        rom = ROM.read_bytes()
        slot = rom[0x125DDC:0x126BD0]
        self.assertEqual(
            rom[0x125DC4:0x125DC8],
            struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)),
        )
        text = (C / SOURCE).read_text()
        start = text.index("extern u8 D_800CC2D0[];")
        body = text[start : text.index("#undef RECORD_COORD", start) + 19]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">888I", code), struct.unpack(">893I", slot)
                )
            ),
            214,
        )
        replay(slot, code, body, rom)
