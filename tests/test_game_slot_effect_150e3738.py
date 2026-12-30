"""Replay the type 0x27 slot effect against the US update callback."""

from pathlib import Path
import struct
import unittest
import hashlib

ROM = Path(__file__).resolve().parents[2] / "conker/conker.us.bin"
ENTRY = 0x150E3738
EFFECT, TRACKED, POINT = 0x10000, 0x11000, 0x12000
HELPERS = (0x150E3514, 0x150ADA68, 0x150ADA20, 0x15143874, 0x15046C80, 0x15145128, 0x151C229C, 0x15103254)


def replay(rom, code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    cpu.mem_write(0xA1034, rom[0x245AF4:0x245B10])

    def put(addr, fmt, *values):
        cpu.mem_write(addr, struct.pack(">" + fmt, *values))

    def read(addr, size):
        return bytes(cpu.mem_read(addr, size))

    def hook(u, pc, size, index):
        a, b, c, d = (u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4))
        sp = u.reg_read(r.UC_MIPS_REG_SP)
        args = ()
        result = 0
        if index == 0:
            assert a == EFFECT
            args = (read(a, 128),)
        elif index == 1:
            value = ((i * 31 + len(calls) * 7) % 64) / 64
            bits = struct.unpack(">I", struct.pack(">f", value))[0]
            u.reg_write(r.UC_MIPS_REG_F0, bits)
        elif index == 2:
            result = (i * 0x1234567 + len(calls) * 0x3456789) & 0xFFFFFFFF
        elif index == 3:
            args = a, b
            put(c, "f", -7.5)
            put(d, "f", 12.25)
        elif index == 4:
            assert d == EFFECT + 84
            args = read(a, 12), b, c
            result = group & 1
            if result:
                put(d, "f", 18.5)
                u.mem_write(d + 4, bytes(range(18)))
        elif index == 5:
            assert a == b
            args = (read(a, 12),)
            result = (group >> 1) & 1
            put(c, "f", 128.0 if result else 0.0)
            put(d, "f", 1 / 128 if result else 0.0)
            put(b, "3f", 0.5, -0.25, 0.125)
        elif index == 6:
            packet = struct.unpack(">I", read(sp + 20, 4))[0]
            args = (
                read(a, 12),
                b,
                c,
                d,
                read(sp + 16, 4),
                read(packet, 91),
                read(packet + 92, 8),
                read(sp + 24, 84),
            )
            result = EFFECT if (group >> 2) & 1 or sum(k == 6 for k, _ in calls) else 0
        elif index == 7:
            assert d == EFFECT + 40
            args = a, b, c, read(d, 12), read(sp + 16, 12)
        calls.append((index, args))
        u.reg_write(r.UC_MIPS_REG_V0, result)

    for index, pc in enumerate(HELPERS):
        put(pc, "I", 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc, user_data=index)

    for i in range(512):
        group, case = divmod(i, 16)
        calls = []
        cpu.mem_write(EFFECT, bytes(128))
        put(EFFECT, "BB", 0x27, 0x91)
        put(EFFECT + 12, "B", 37)
        old = (1, 2, 3)
        target = old if case in (4, 7) else (4, 6, 3) if case in (2, 5, 9) else (80, -60, 100)
        put(EFFECT + 16, "10f", *old, *target, 44, -25, 15, 5)
        tracked = TRACKED if case in (1, 2, 3, 4, 12) else 0
        put(TRACKED, "I", int(case != 1))
        put(TRACKED + 20, "3f", *target)
        put(POINT, "3f", *target)
        timer = {8: 1, 9: 3, 10: -2}.get(case, 0)
        put(EFFECT + 60, "IIi", tracked, 26, timer)
        put(EFFECT + 76, "3f", (0, 1, 2.75, 4.0)[group // 8], case % 4, -10000)
        cpu.mem_write(EFFECT + 88, bytes(range(18, 36)))
        put(EFFECT + 108, "I", 0x12345678)
        put(EFFECT + 113, "B", group % 5)
        put(
            EFFECT + 116,
            "IIh",
            0x12340,
            POINT if case in (6, 7, 12) else 0,
            {11: 0, 12: -1, 13: 1, 14: 99}.get(case, -99),
        )
        put(0xBE9E4, "I", 1 + (group % 3))
        put(0xBE9A4, "f", (0, 0.5, 1, 2)[group % 4])
        for reg, val in (
            (r.UC_MIPS_REG_A0, EFFECT),
            (r.UC_MIPS_REG_SP, 0x50000),
            (r.UC_MIPS_REG_RA, 0x15000000),
        ):
            cpu.reg_write(reg, val)
        cpu.emu_start(ENTRY, 0x15000000, count=10000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        assert cpu.reg_read(r.UC_MIPS_REG_SP) == 0x50000
        yield read(EFFECT, 128), calls


def native_check(source, rows):
    import subprocess
    import tempfile
    from tools.tests.test_game_projected_packet_draw import native_command

    def snapshot(actor):
        return (
            actor[16:40]
            + actor[60:64]
            + actor[68:72]
            + actor[76:88]
            + struct.pack(">i", struct.unpack_from(">h", actor, 124)[0])
        )

    data = bytearray()
    for actor, calls in rows:
        for index, args in calls:
            data.append(index)
            if index == 0:
                data.extend(snapshot(args[0]))
            else:
                for arg in args:
                    data.extend(arg if isinstance(arg, bytes) else struct.pack(">I", arg))
        data.extend(snapshot(actor))

    prefix = """#include <ultra64.h>
typedef struct { f32 x, y, z; } vertex;
typedef struct { u8 type; } struct102;
void func_150E3514(u8 *);
extern f32 D_800BE9A4;
"""
    for name in ("Generated1104D0Actor", "SlotEffect150E3020"):
        end = source.index("} " + name + ";") + len(name) + 3
        prefix += source[source.rindex("typedef struct {", 0, end) : end] + "\n"
    body = source[
        source.index("typedef struct {\n    s16 values[9];") : source.index("/* Submit this actor")
    ]
    fixture = Path(__file__).with_name("fixtures") / "slot_effect_150e3738.c"
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / "slot.c"
        c.write_text(prefix + body + fixture.read_text())
        exe = c.with_suffix("")
        for opt in ("-O0", "-O2", "-O3"):
            subprocess.run(
                [*native_command(opt), "-fno-strict-aliasing", c, "-o", exe], cwd=ROM.parents[1], check=True
            )
            result = subprocess.check_output([exe])
            if result != data:
                first = next(
                    (i for i, (a, b) in enumerate(zip(result, data)) if a != b), min(len(result), len(data))
                )
                raise AssertionError((opt, first, result[first : first + 12], data[first : first + 12]))
    print(f"Native -O0, -O2 and -O3 matched {len(data)} trace bytes")


def schedule(raw):
    words = list(struct.unpack(">566I", raw))
    order = list(range(566))
    order[151:162] = [152, 153, 155, 156, 158, 159, 161, 151, 154, 160, 157]
    # Copy the sound position before sampling the independent RNG.
    order[217:227] = [219, 221, 222, 223, 224, 226, 217, 218, 225, 220]
    order[282:298] = [282, 283, 284, 291, 286, 285, 294, 289, 290, 287, 288, 293, 292, 297, 296, 295]
    def fp(i, *regs):
        fields = (16,) if len(regs) == 1 else (6, 11, 16)
        for shift, reg in zip(fields, regs, strict=True):
            words[i] += (reg - (words[i] >> shift & 31)) << shift

    for i, reg in (
        (282, 4),
        (283, 8),
        (284, 10),
        (285, 4),
        (287, 6),
        (288, 10),
        (290, 6),
        (293, 8),
        (297, 4),
    ):
        fp(i, reg)
    fp(286, 6, 4, 8)
    fp(289, 8, 10, 4)
    fp(292, 4, 6, 10)
    # Annul the first load on loop exit.
    words[479] += 0x20001
    order[480] = 219
    # The secondary loop is direct, including both read-only scale loads.
    return [words[i] for i in order], order


def guards(raw, relocations):
    def spec(index):
        rows = relocations.get(index * 4, [])
        if not rows:
            return "-"
        (pair,) = rows
        return ":".join(pair)

    words, order = schedule(raw)
    for i, (before, after) in enumerate(zip(struct.unpack(">566I", raw), words, strict=True)):
        old, new = spec(i), spec(order[i])
        if before != after or old != new:
            yield [f"0x{i * 4:X}", f"0x{before:08X}", f"0x{after:08X}", old, new]


def make_candidate(source, *, check_raw=True):
    """Require a complete in-slot function and unchanged neighboring relocations."""
    import subprocess
    import tempfile
    from tools.experiments.game_actor_state_tick_integration import same_functions, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    project = ROM.parent
    name = "func_150E3738"
    target = "build/src/game/generated_1104D0.c.o"
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "conker"
        (stage / "src/game").mkdir(parents=True)
        (stage / "build/src/game").mkdir(parents=True)
        for item in (
            "include",
            "tools",
            "retail_layout.us.txt",
            "asm",
            "Makefile",
            "retail_word_patches.us.csv",
        ):
            (stage / item).symlink_to(project / item)
        for item in ("ido", "tools", "scripts"):
            (stage.parent / item).symlink_to(project.parent / item)
        (stage / "src/game/generated_1104D0.c").write_text(source)
        result = subprocess.run(
            ["make", "--no-print-directory", target], cwd=stage, capture_output=True, text=True
        )
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        count = same_functions(project / target, stage / target, (name,))
        raw, refs = payload(stage / target, name)
        if len(raw) != 2264 or any(
            sym.startswith("__retail_overflow_") for rows in refs.values() for _, sym in rows
        ):
            raise ValueError("Slot effect candidate does not fit the original slot")
        elf = (project / "build/conker.us.elf").read_bytes()
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        if check_raw:
            import csv
            import shlex

            if count != 12:
                raise AssertionError("Unexpected neighbor count")
            recipe = shlex.split(result.stdout.splitlines()[0])
            if recipe[-3:] != ["-o", target + ".compact", "src/game/generated_1104D0.c"]:
                raise AssertionError("Unexpected IDO recipe")
            compiled = subprocess.run(recipe, cwd=stage, capture_output=True, text=True)
            if compiled.returncode:
                raise RuntimeError(compiled.stdout + compiled.stderr)
            body, bindings = payload(stage / (target + ".compact"), name)
            with (stage / "retail_word_patches.us.csv").open(newline="") as ledger:
                rows = [row[2:7] for row in csv.reader(ledger) if row[1:2] == [name]]
            if len(rows) != 36 or rows != list(guards(body, bindings)):
                raise AssertionError("Unexpected slot effect guard fields")
            sites = [i for i, rows in bindings.items() if any(n == ".rodata" for _, n in rows)]
            if sorted(sites) != [1992, 2036, 2040, 2044]:
                raise AssertionError("Unexpected scale relocations")
            symbols[".rodata"] = symbols["D_800A1048"]
            if symbols[".rodata"] != 0x800A1048 or symbols["D_800A104C"] != 0x800A104C:
                raise AssertionError("Unexpected scale locations")
            before = struct.pack(">566I", *bound_blob(body, bindings, symbols, elf_order=True))
            if (
                hashlib.sha256(before).hexdigest()
                != "5ecd64052a01eed57492fce6d304d8b4221f51ff5bbb5bf849d55fdfc64e5f15"
            ):
                raise AssertionError("Unexpected unpatched slot effect code")
            rom = ROM.read_bytes()
            if rom[0x245B08:0x245B10] != struct.pack(">ff", 1093, 1548):
                raise AssertionError("Unexpected US scale constants")
            if before[247*4:269*4] != rom[0x110BE8 + 247*4:0x110BE8 + 269*4]:
                raise AssertionError("Probe copy differs before guards")
            if before[481*4:] != rom[0x110BE8 + 481*4:0x1114C0]:
                raise AssertionError("Secondary emission loop differs before guards")
            compare(rom, before)
        words = bound_blob(raw, refs, symbols, elf_order=True)
        retail = struct.unpack_from(">566I", ROM.read_bytes(), 0x110BE8)
        same = sum(a == b for a, b in zip(words, retail, strict=True))
        print(f"{count} unchanged neighbors, {same}/566 equal words")
        return struct.pack(">566I", *words)


def compare(rom, candidate):
    expected = replay(rom, rom[0x110BE8:0x1114C0])
    for i, (left, right) in enumerate(zip(expected, replay(rom, candidate), strict=True)):
        if left != right:
            raise AssertionError(f"Case {i} differs")


class SlotEffectTest(unittest.TestCase):
    def test_production(self):
        rom = ROM.read_bytes()
        source = (ROM.parent / "src/game/generated_1104D0.c").read_text()
        slot = make_candidate(source)
        self.assertEqual(slot, rom[0x110BE8:0x1114C0])
        compare(rom, slot)
        native_check(source, replay(rom, slot))

    def test_reference(self):
        rom = ROM.read_bytes()
        table = 0x8B4A8 + 0x1A4AC0
        self.assertEqual(struct.unpack_from(">I", rom, table + 0x27 * 0x34)[0], ENTRY)
        rows = list(replay(rom, rom[0x110BE8:0x1114C0]))
        self.assertEqual(len(rows), 512)
        events = [k for _, calls in rows for k, _ in calls]
        self.assertEqual(events.count(6), 891)
        self.assertEqual(events.count(7), 416)
        for i, (actor, calls) in enumerate(rows):
            case = i % 16
            ids = [k for k, _ in calls]
            if case in (1, 5, 8, 10):
                self.assertEqual(ids, [0])
            if case in (6, 7, 12):
                self.assertNotIn(7, ids)
            if case in (2, 4):
                self.assertEqual(struct.unpack_from(">II", actor, 60)[0], 0)
                self.assertEqual(struct.unpack_from(">i", actor, 68)[0], 30)
            if case == 11:
                self.assertEqual(ids[:2], [0, 1])

    def test_timer_mutation(self):
        rom = ROM.read_bytes()
        code = bytearray(rom[0x110BE8:0x1114C0])
        code[103 * 4 + 3] = 31
        with self.assertRaisesRegex(AssertionError, "Case 2 differs"):
            compare(rom, bytes(code))
