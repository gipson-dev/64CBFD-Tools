"""Verify the two settings menus and their switch tables against the US game."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x151E3344
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
OWNER = "src/game/generated_20AE20.c"
SOURCE = "src/game/settings_menu.c"
NAME = "func_151E3344"


def replay(slot, rom, N=512):
    from unicorn import (
        Uc,
        UC_ARCH_MIPS,
        UC_MODE_MIPS32,
        UC_MODE_BIG_ENDIAN,
        UC_HOOK_CODE,
        mips_const as r,
    )
    import random

    helpers = {
        0x10000000 + ((x & 0x3FFFFFF) << 2)
        for x in struct.unpack(">968I", slot)
        if x >> 26 == 3
    }
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    for a, n in [(0, 0x200000), (0x15000000, 0x200000), (0x10000000, 0x20000)]:
        u.mem_map(a, n)
    u.mem_write(ENTRY, slot)
    pos = 0x24252C + 0xAB64C - 0x9DA6C
    u.mem_write(0xAB64C, rom[pos : pos + 0x400])
    u.mem_write(0x8FE6C, rom[0x23492C:0x23495C])
    u.mem_write(0xE0BD8, struct.pack(">I", 0x120000))
    u.mem_write(
        0x120000, struct.pack(">128I", *[0x110000 + 16 * k for k in range(128)])
    )
    u.mem_write(0x8FDD4, struct.pack(">I", 0x130000))
    seen = set()
    calls = set()
    ev = []

    def hook(u, pc, n, user):
        if pc not in helpers:
            seen.add((pc - ENTRY) // 4)
            return
        calls.add(pc)
        ev.append(pc)
        a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4)]
        if pc == 0x15047D60:
            ev.append(u.reg_read(r.UC_MIPS_REG_F12) & 0xFFFFFFFF)
            u.reg_write(r.UC_MIPS_REG_F0, 0x3E800000)
        elif pc == 0x150497E0:
            points = struct.unpack(">4I", u.mem_read(a + 4 * b, 16))
            ev.extend((b, c, *points))
            u.reg_write(r.UC_MIPS_REG_F0, points[1])
        elif pc == 0x15042E3C:
            ev.append(a)
            if 0x800AB89C <= a <= 0x800AB8BC:
                ev.append(b)
            if a == 0x800AB8BC:
                ev.append(c)
        elif pc == 0x1504332C:
            ev.extend((a, b, c, e))
        elif pc == 0x150432FC:
            ev.extend((a, b))
        else:
            assert pc in (0x15042D94, 0x10010F30), hex(pc)
            ev.extend(
                (
                    a,
                    b,
                    c,
                    e,
                    struct.unpack(
                        ">I", u.mem_read(u.reg_read(r.UC_MIPS_REG_SP) + 16, 4)
                    )[0],
                )
            )
        u.reg_write(r.UC_MIPS_REG_V0, 0)

    for pc in helpers:
        u.mem_write(pc, bytes.fromhex("03e0000800000000"))
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(slot) - 1)
    lo = rom[0x23492C : 0x23492C + 23]
    hi = rom[0x234944 : 0x234944 + 23]
    inputs = bytearray(struct.pack("<I", N) + rom[pos : pos + 68] + lo + hi)
    want = bytearray()
    masks = struct.unpack_from(">10I", rom, pos + 0x108)

    def put(addr, t, *v):
        u.mem_write(addr, struct.pack(">" + t, *v))

    def get(addr, t):
        return struct.unpack(">" + t, u.mem_read(addr, struct.calcsize(">" + t)))[0]

    for i in range(N):
        rng = random.Random(1513344 + i)
        pick = rng.choice
        if i % 4 == 0:
            mask = 0x200200
        elif i % 4 == 1:
            mask = pick(masks)
        else:
            mask = sum(1 << j for j in rng.sample(range(23), rng.randint(2, 9)))
        carousel = int(i % 4 != 0)
        arrows = 1 - carousel
        fade = arrows
        opacity = pick([0, 128, 254, 255])
        sel = pick([j for j in range(23) if mask & (1 << j)])
        keys = pick([0, 1, 2, 4, 8, 9, 16, 32])
        ticks = pick([1, 2, 4])
        fadeTime = pick([-255, -92, 100, 240, 255])
        last = rng.randrange(2)
        phase = pick([0.0, 0.0, 0.0, 0.5, 0.95]) if carousel else 0.0
        rate = pick([-0.075, 0.075]) if phase else 0.0
        move = pick([0.0, 0.0, 0.5, 0.95]) if arrows else 0.0
        data = bytearray(pick([a, b, rng.randint(a, b)]) for a, b in zip(lo, hi))
        if i % 7 == 0:
            j = next(k for k in range(23) if not (mask & (1 << k)))
            data[j] = 255 if i % 2 else 50
        args = (mask, carousel, arrows, opacity, fade)
        inputs += (
            struct.pack(
                "<8IiI3f", *args, sel, keys, ticks, fadeTime, last, phase, rate, move
            )
            + data
        )
        ev.clear()
        u.mem_write(0xE0BE0, bytes(data))
        put(0x8FE34, "B", sel)
        put(0x130020, "H", keys)
        put(0xBE9E4, "I", ticks)
        put(0xE0A82, "hb", fadeTime, 1)
        put(0x8FDE4, "b", last)
        put(0x8FDE0, "b", 0)
        put(0x8FE38, "2f", phase, rate)
        put(0x8FDE8, "f", move)
        for j, v in enumerate(args[:4]):
            u.reg_write(r.UC_MIPS_REG_A0 + j, v)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
        u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
        put(0x180010, "I", fade)
        u.emu_start(ENTRY, 0x15000040, count=50000)
        assert (
            u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
            and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
        )
        for addr, t in [
            (0x8FE34, "B"),
            (0x130020, "H"),
            (0xE0A82, "h"),
            (0xE0A84, "b"),
            (0x8FDE4, "b"),
            (0x8FDE0, "b"),
            (0x8FE38, "I"),
            (0x8FE3C, "I"),
            (0x8FDE8, "I"),
        ]:
            ev.append(get(addr, t) & 0xFFFFFFFF)
        want += struct.pack("<%dI" % len(ev), *ev) + u.mem_read(0xE0BE0, 23)
    assert calls == helpers and len(seen) >= 952
    print(N, len(seen), len(calls), len(want), sorted(set(range(968)) - seen)[:38])
    return inputs, want


def native(text, rom, inputs, want):
    import tempfile, subprocess
    from tools.tests.test_game_projected_packet_draw import native_command

    k = text.index("} TitleInputView;")
    pre = text[text.rindex("typedef struct {", 0, k) : k + len("} TitleInputView;")]
    for k in [0xAB9E4, 0xAB9E8, 0xABA1C, 0xABA20, 0xABA24, 0xABA28]:
        literal = struct.unpack_from(">f", rom, 0x24252C + k - 0x9DA6C)[0]
        pre += "f32 D_800%05X=%sf;\n" % (k, literal.hex())
    body = text[
        text.index("extern s8 D_800AB64C") : text.index("#undef SETTING_TEXT") + 19
    ]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "candidate.h").write_text(pre + body)
        (p / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/settings_151e3344.c").read_bytes()
        )
        for opt in ["-O0", "-O2"]:
            args = native_command(opt) + [
                "-Wno-unused-variable",
                "-fno-strict-aliasing",
                "-fno-builtin",
                "-Wno-maybe-uninitialized",
                str(p / "test.c"),
                "-o",
                str(p / "test"),
            ]
            subprocess.run(args, cwd=ROOT, check=True)
            got = subprocess.check_output([str(p / "test")], input=inputs)
            if got != want:
                raise AssertionError("settings or helper trace differs")
            print(opt, len(got))


def compile_candidate(body):
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    text = (C / SOURCE).read_text()
    assert text.count(body) == 1
    from tools.experiments.game_actor_classifier_candidates import sections
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

    owner = "build/" + OWNER + ".o"
    make = subprocess.check_output(["make", "-nB", owner], cwd=C, text=True)
    (args,) = [
        shlex.split(part)
        for line in make.splitlines()
        for part in line.split(" && ")
        if part.startswith("../ido/") and part.endswith(" " + SOURCE)
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory(dir=C / "build") as tmp:
        obj = Path(tmp) / "settings.o"
        args[-2] = obj.relative_to(C).as_posix()
        subprocess.run(args, cwd=C, check=True)
        raw, refs = payload(obj, NAME)
        parts = sections(obj)

    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY
    base = symbols["jtbl_800AB9EC"]
    assert base == 0x800AB9EC and symbols["jtbl_800ABA04"] == base + 24
    symbols[".rodata"] = base
    table = parts[".rodata"][1]
    relocs = parts[".rel.rodata"][1]
    assert len(table) == 48 and len(relocs) == 96
    retail_table = ROM.read_bytes()[base - 0x7FE5B540:base - 0x7FE5B540 + 48]
    address, data = sections(C / "build/conker.us.elf")[".game_data"]
    assert data[base-address:base-address+48] == retail_table
    for index, (offset, info) in enumerate(struct.iter_unpack(">II", relocs)):
        assert offset == index * 4 and info & 255 == 2  # R_MIPS_32
        string, value = struct.unpack_from(">II", parts[".symtab"][1], (info >> 8) * 16)
        assert parts[".strtab"][1][string:].split(b"\0", 1)[0] == b".text" and value == 0
        delta, = struct.unpack_from(">I", table, offset)
        assert delta % 4 == 0 and delta < len(raw)
        assert ENTRY + delta == struct.unpack_from(">I", retail_table, offset)[0]

    words = bound_blob(raw, refs, symbols, elf_order=True)
    assert len(refs) == 178
    assert [off for off, rows in sorted(refs.items()) if rows[0][1] == ".rodata"] == [
        0x76C, 0x774, 0x8E0, 0x8E8
    ]
    assert f",{NAME}," not in (C / "retail_word_patches.us.csv").read_text()
    retail = ROM.read_bytes()[0x2107F4:0x211714]
    assert struct.pack(">968I", *words) == retail
    padded, bindings = payload(C / owner, NAME)
    assert raw == padded
    assert list(bindings.items()) == [
        (off, [(kind, "jtbl_800AB9EC" if sym == ".rodata" else sym) for kind, sym in rows])
        for off, rows in refs.items()
    ]
    assert (
        struct.pack(">968I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class SettingsTest(unittest.TestCase):
    def test_settings(self):
        rom = ROM.read_bytes()
        for address in (0x20C834, 0x20DFD8):
            self.assertEqual(
                rom[address : address + 4],
                struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)),
            )
        text = (C / SOURCE).read_text()
        code = compile_candidate(
            text[
                text.index("extern s8 D_800AB64C") : text.index("#undef SETTING_TEXT")
                + 19
            ]
        )
        self.assertEqual(code, rom[0x2107F4:0x211714])
        inputs, want = replay(code, rom)
        native(text, rom, inputs, want)
        for old, new in [
            ("i + 1 != half", "i + 1 == half"),
            ("y + 22", "y + 21"),
            ("D_800E0A82 += 92", "D_800E0A82 += 91"),
            ("value * 1000", "value * 100"),
        ]:
            self.assertIn(old, text)
            with self.assertRaisesRegex(
                AssertionError, "settings or helper trace differs"
            ):
                native(text.replace(old, new), rom, inputs, want)
