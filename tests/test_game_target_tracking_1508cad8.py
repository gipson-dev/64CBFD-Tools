"""Verify target leading, steering and buttons against retail."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x1508CAD8
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_B3020.c"
NAME = "func_1508CAD8"


def guards(raw, refs):
    w = struct.unpack(">859I", raw)
    out = list(w)

    def pos(i):
        return i + (i > 300) + (i > 301) + (i > 746) - (373 <= i <= 427)

    for i, x in enumerate(w):
        op = x >> 26
        if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or (op == 17 and (x >> 21) & 31 == 8):
            j = i + 1 + ((x & 65535) ^ 32768) - 32768
            out[i] += pos(j) - pos(i) - (j - i)
    # Preserve dx before the lateral adjustment and separate successive multiplies.
    extra = {300: 0x46000006 | (14 << 11) | (12 << 6), 301: 0, 746: w[827]}
    out[302:306] = [w[303] - (2 << 11), w[302] + (2 << 6), w[305], w[304] + (2 << 16)]
    # Keep the wrapped error in f2 until the pitch calculation, avoiding a reload.
    out[367] = 0x46000006 | (2 << 6)
    out[371] -= 2 << 6
    out[375] = 0
    for i in range(373, len(w)):
        x = out[i]
        op = x >> 26
        fmt = (x >> 21) & 31
        fields = (
            (16,)
            if op in (49, 57)
            else (
                (11,)
                if op == 17 and fmt in (0, 4)
                else (6, 11, 16) if op == 17 and fmt in (16, 20) else ()
            )
        )
        mapping = (
            {4: 8, 8: 4, 6: 10, 10: 6, 2: 14}
            if i <= 420
            else {4: 8, 8: 4, 6: 10, 10: 6}
        )
        if i < 392:
            mapping = {10: 4, 8: 2, 6: 10}
        for k in fields:
            r = (x >> k) & 31
            out[i] += (mapping.get(r, r) - r) << k
    out[372:428] = out[373:428] + [w[372] - (2 << 16)]
    # Charge spill slot and tail-merged player load in the branch delay slot.
    for i in (682, 692):
        out[i] -= 8
    out[745:747] = [w[746], w[745] + 1]
    dest = {pos(i // 4) * 4: v for i, v in refs.items()}
    rows = []
    expanded = []
    for i, x in enumerate(w):
        expanded.append(out[i])
        if i in extra:
            expanded.append(extra[i])
        after = (
            ":".join(dest[(i + (i > 300) + (i > 301) + (i > 746)) * 4][0])
            if (i + (i > 300) + (i > 301) + (i > 746)) * 4 in dest
            else "-"
        )
        if out[i] != x or i in extra or 372 <= i <= 427 and i * 4 in refs:
            rel = ":".join(refs[i * 4][0]) if i * 4 in refs else "-"
            insert = f"0x{extra[i]:08X}" if i in extra else ""
            rows.append(
                f"generated_B3020,func_1508CAD8,0x{i*4:X},0x{x:08X},0x{out[i]:08X},{rel},{after},Normalize target tracking register allocation and scheduling,{insert},,false"
            )
    return rows, expanded, dest


def native(body, inputs, want):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "cases.bin").write_bytes(inputs)
        (t / "candidate.h").write_text(body)
        (t / "test.c").write_bytes(
            (ROOT / "tools/tests/fixtures/target_tracking_1508cad8.c").read_bytes()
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
            ("0.125f", "0.25f"),
            ("0xFFFF0FFF", "0xFFFFFFFF"),
            ("1.25f", "2.5f"),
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

    pool = rom[0x24252C:0x24254C]
    helpers = [0x1505EEF4, 0x1505A630, 0x15144BC8, 0x15048758, 0x15048560, 0x150DA5EC]
    player, camera, pad, target, track, view = range(0x110000, 0x170000, 0x10000)
    base = 0xCC2D0

    def vm(binary):
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, binary)
        u.mem_write(0x9DA6C, pool)
        events = []
        seen = set()

        def hook(u, pc, n, user):
            if pc not in helpers:
                seen.add(pc)
                return
            id = helpers.index(pc) + 1
            events.append(id)
            a, b, c = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(3)]
            x, y = [u.reg_read(r.UC_MIPS_REG_F0 + i) & 0xFFFFFFFF for i in (12, 14)]
            if id == 1:
                events.append(a)
                u.reg_write(r.UC_MIPS_REG_V0, 0 if scenario == 1 else target)
            elif id == 2:
                events.extend([x, y, c])
                u.reg_write(r.UC_MIPS_REG_V0, scenario * 4096 & 65535)
            elif id == 3:
                events.append(x)
                f = struct.unpack(">f", struct.pack(">I", x))[0]
                u.reg_write(
                    r.UC_MIPS_REG_F0,
                    struct.unpack(">I", struct.pack(">f", f + 360))[0] if f < 0 else x,
                )
            elif id == 4:
                events.extend([a - player, int.from_bytes(u.mem_read(a, 4), "big")])
            elif id == 5:
                events.append(x)
                u.reg_write(r.UC_MIPS_REG_F0, 0x3F000000)
            else:
                events.extend([a - 0x80000000 - base, b])

        for pc in helpers:
            u.mem_write(pc, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        u.hook_add(UC_HOOK_CODE, hook, begin=ENTRY, end=ENTRY + len(binary) - 1)

        def run(mem, args):
            events.clear()
            for p, v in mem.items():
                u.mem_write(p, bytes(v))
            for i, x in enumerate(args[:4]):
                u.reg_write(r.UC_MIPS_REG_A0 + i, x & 0xFFFFFFFF)
            u.mem_write(0x180010, struct.pack(">ii", *args[4:]))
            u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
            u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, 0x15000040, count=1600)
            assert (
                u.reg_read(r.UC_MIPS_REG_PC) == 0x15000040
                and u.reg_read(r.UC_MIPS_REG_SP) == 0x180000
            )
            return (
                u.reg_read(r.UC_MIPS_REG_V0),
                [u.mem_read(p, n) for p, n in blocks],
                tuple(events),
            )

        return run, seen

    retail, coverage = vm(slot)
    candidate, _ = vm(code)
    total = 320
    inputs = bytearray(struct.pack("<I8I", total, *struct.unpack(">8I", pool)))
    want = bytearray()
    for scenario in range(total):
        i = scenario
        idx = i % 4
        actor = base + idx * 0x32C
        blocks = [
            (actor, 0x32C),
            (player, 512),
            (camera, 900),
            (pad, 4),
            (target, 512),
            (track, 6400),
            (view, 128),
            (0xE0BD0, 1),
            (0xBE9AC, 4),
            (0xBE9E4, 4),
        ]
        mem = {p: bytearray(n) for p, n in blocks}
        fields = {p: [] for p, n in blocks}

        def put(p, k, t, v):
            struct.pack_into(">" + t, mem[p], k, v)
            fields[p].append((k, struct.calcsize(">" + t)))

        def swap(p, data):
            buf = bytearray(data)
            for k, n in fields[p]:
                buf[k : k + n] = buf[k : k + n][::-1]
            return buf

        mem[0xD23B0] = struct.pack(">I", track)
        mem[0xBE628] = struct.pack(">I", view)
        put(actor, 0x31C, "I", player)
        put(actor, 0x318, "I", camera if i & 4 else 0)
        put(camera, 0x36C, "I", pad)
        put(
            player,
            0x78,
            "B",
            [3, 9, 0x15, 0x38, 0x1B, 0x41, 0x24, 0x18, 0x23, 0x14, 0x3F, 0x16, 2][
                i % 13
            ],
        )
        put(target, 0, "I", 31 if i % 9 == 0 else 1)
        for k, v in enumerate(
            [0 if i % 11 == 0 else i * 4, 31, 0 if i % 11 == 0 else -45]
        ):
            put(target, 20 + k * 4, "f", v)
            put(target, 44 + k * 4, "f", v - 2)
            put(target, 420 + k * 2, "h", v // 2)
        for k in [0x76, 0x7A]:
            put(actor, k, "H", 0x7FF0)
        put(actor, 64, "f", 180)
        put(pad, 0, "H", 1)
        for k in [0x8A, 0x8C]:
            put(player, k, "H", 1)
        for k in [0x16C, 0x170, 0x174, 0x178, 0x90, 0x140]:
            put(player, k, "f", i % 8 * 45)
        for k in [420, 424]:
            put(camera, k, "f", 2)
        put(view, 108, "f", 3)
        put(view, 112, "f", 4)
        put(track, 0x16BC, "h", 185 if i & 1 else 0)
        put(track, 0x16B4, "f", 2)
        for k in [0x17A8, 0x17E8, 0x1828, 0x1868]:
            put(track, k + 4 * idx, "f", 0 if k != 0x1868 else [0.25, 1, 2][i % 3])
        put(track, 0x16C0 + 4 * idx, "I", 0xFFFFFFFF if i & 2 else 0)
        put(track, 0x29C + 4 * idx, "i", i % 3 - 1)
        put(0xE0BD0, 0, "B", i % 5)
        put(0xBE9AC, 0, "I", i)
        put(0xBE9E4, 0, "i", 1)
        args = (
            idx,
            -1 if i == 0 else 0x3003,
            (i >> 1) & 1,
            (i >> 3) & 1,
            0 if i % 3 else -9,
            12 if i % 7 else 0,
        )
        inputs.extend(struct.pack("<6i", *args))
        for p, n in blocks:
            inputs.extend(swap(p, mem[p]))
        result = retail(mem, args)
        assert result == candidate(mem, args), i
        ret, data, events = result
        want.extend(struct.pack("<I", ret))
        for (p, n), v in zip(blocks, data):
            if p in (actor, player, camera, pad, track):
                want.extend(swap(p, v)[: {actor: 0x318, camera: 0x36C}.get(p, n)])
            else:
                assert v == mem[p]
        want.extend(struct.pack("<%dI" % len(events), *events))
    print(total, len(coverage))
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
        if line.startswith("../ido/")
        and line.endswith(" build/" + SOURCE)
        and "-Wo,-loopunroll,0" in line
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
        struct.pack(">862I", *adjusted), reloc, symbols, elf_order=True
    )
    retail = ROM.read_bytes()[0xB9F88:0xBAD00]
    assert struct.pack(">862I", *adjusted) == retail
    padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
    assert (
        struct.pack(">862I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class TargetTracking(unittest.TestCase):
    def test_tracking(self):
        rom = ROM.read_bytes()
        slot = rom[0xB9F88:0xBAD00]
        self.assertEqual(
            rom[0xB829C:0xB82A0],
            struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)),
        )
        text = (C / SOURCE).read_text()
        start = text.index("extern s8 D_800872D8[];", text.index("s32 func_1508CAD8("))
        body = text[start : text.index("#undef AIM", start) + 10]
        code = compile_candidate(body)
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">859I", code), struct.unpack(">862I", slot)
                )
            ),
            305,
        )
        replay(slot, code, body, rom)
