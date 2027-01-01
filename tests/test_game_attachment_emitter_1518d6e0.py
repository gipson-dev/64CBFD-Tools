"""Verify the attachment emitter, relocation guards and native state."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x1518D6E0
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_1BA1D0.c"
NAME = "func_1518D6E0"


import hashlib
import random


def emitter_schedule(raw, refs):
    import struct

    w = struct.unpack(">750I", raw)
    order = list(range(750))
    order[128:130] = [129, 128]
    # Fold the lookup index copy into the arithmetic shift. Fill the release delay slot.
    order[149:366] = [
        *range(150, 221),
        222,
        221,
        *range(223, 362),
        363,
        362,
        365,
        364,
        365,
    ]
    # IDO delays the Y zero until the Z clamp exits. Retail sets it
    # before either clamp and loads the preset on both exit paths.
    if w[295] == 0x4600103C:
        assert w[323:330] == (
            0x44809000, 0xE52C0038, 0x44809000, 0x8D280054,
            0xE5320034, 0x9118003E, 0x8E040000,
        )
        order[294:329] = [325, *range(295, 323), 326, 324, 326, 327, 329, 328]
    else:
        assert w[295] == 0x44809000
    order[386:408] = [
        398,
        *range(386, 393),
        399,
        390,
        *range(393, 398),
        403,
        400,
        401,
        402,
        404,
        405,
        406,
    ]
    # Reuse 1.0f in f20, and schedule the two spawn position stores by path.
    order[472:609] = [
        476,
        473,
        474,
        476,
        477,
        478,
        483,
        479,
        485,
        480,
        481,
        484,
        482,
        *range(486, 607),
        608,
        607,
        635,
    ]
    order[698:730] = [
        699,
        698,
        *range(701, 708),
        708,
        709,
        710,
        711,
        712,
        *range(713, 728),
        729,
        728,
        732,
    ]
    order[174:176] = [176, 175]
    # IDO now finishes X before negating the radius for Y. The negation
    # moved from word 597 to 602 and the five intervening words moved up.
    if w[602] == 0x46006207:
        assert w[597:602] == (0x46126082, 0, 0x46041182, 0xE6260008, 0xC7AA0098)
        order = [602 if j == 597 else j - 1 if 598 <= j <= 602 else j for j in order]
    else:
        assert w[597] == 0x46006207
    assert len(order) == 750
    out = [w[i] for i in order]
    dest = {4 * i: refs[4 * j] for i, j in enumerate(order) if 4 * j in refs}

    def rename(i, m):
        x = out[i]
        op = x >> 26
        for s in (
            [21, 16, 11]
            if not op
            else [21]
            if op in (49, 57, 53, 61)
            else []
            if op in (3, 17)
            else [21, 16]
        ):
            r = x >> s & 31
            out[i] += (m.get(r, r) - r) << s

    for i in range(13, 737):
        rename(i, {20: 18, 18: 19, 19: 20})
    out[1], out[8], out[9] = w[9], w[1], w[8]
    rename(2, {20: 18})
    for i in range(128, 145):
        rename(i, {4: 5, 5: 4})
    for i in (147, 149):
        rename(i, {14: 7})
    for i in (478, 480):
        out[i] += (20 - 2) << 16
    for i in (29, 32, 36, 730, 731):
        rename(i, {25: 15})
    for i in (84, 729, 732, 733):
        rename(i, {15: 13})
    for i in (380, 393, 716, 724, 725):
        rename(i, {24: 14})
    for i in (726, 727):
        rename(i, {14: 25})
    for i in (172, 174, 175):
        rename(i, {2: 24, 24: 2, 13: 15, 15: 13})
    for i in (569, 574, 581, 582, 587, 590, 593, 594, 595, 601, 619, 620, 631):
        assert out[i] >> 21 & 31 == 29
        out[i] += 4
    rename(699, {2: 15})
    for i in (707, 708, 709):
        rename(i, {2: 15, 15: 13, 13: 24})
    # The owner reload always executes in the branch delay slot.
    assert out[698] >> 26 == 20
    out[698] -= 16 << 26
    for delta, indices in [
        (-1, [99, 103, 118, 148, 377, 379, 698]),
        (-2, [392]),
        (1, [150, 222, 232, 283, 362, 541, 556, 562, 564, 607, 728]),
    ]:
        for i in indices:
            assert out[i] >> 26 in (1, 4, 5, 6, 17, 20, 21)
            out[i] += delta
    rows = []
    for i, (x, y) in enumerate(zip(w, out)):
        before = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        after = ":".join(dest[4 * i][0]) if 4 * i in dest else "-"
        if x != y or before != after:
            note = "Normalize attachment emitter register allocation and instruction scheduling"

            rows.append(
                f"generated_1BA1D0,func_1518D6E0,0x{i * 4:X},0x{x:08X},0x{y:08X},{before},{after},{note},,,false"
            )
    return rows, out, dict(sorted(dest.items()))


def replay(code, k, coverage=None, capture=None):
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
    pc0 = 0x1518D6E0
    u.mem_write(pc0, code)

    def w(p, f, *args):
        u.mem_write(p, struct.pack(">" + f, *args))
        if capture is not None and 0x20000 <= p < 0x32000:
            buf = struct.pack("<" + f, *args)
            capture.extend(struct.pack("<II", p, len(buf)) + buf + bytes(-len(buf) % 4))

    def rd(p, n=4):
        return bytes(u.mem_read(p, n))

    def word(p):
        return int.from_bytes(rd(p), "big")

    def reg(i):
        return u.reg_read(i) & 0xFFFFFFFF

    def ret(x):
        u.reg_write(r.UC_MIPS_REG_V0, x)

    def fl(x):
        u.reg_write(r.UC_MIPS_REG_F0, int.from_bytes(struct.pack(">f", x), "big"))

    obj = 0x20000
    actor = 0x22000
    lookup = 0x24000
    rows = 0x25000
    setup = 0x26000
    preset = 0x28000
    anchors = 0x29000
    groups = 0x2A000
    state = k % 32
    w(0x82FA4, "I", 1)
    w(0x8D5E0, "I", lookup)
    w(0x8D620, "4I", 0x1518E524, 0x1518E5D8, 0x1518E66C, 0x1518E6D4)
    w(0xBE9E4, "I", 2)
    w(0xBE9A8, "f", 0.5)
    w(0xA7B5C, "f", 0.25)
    w(obj + 0x10, "I", int(state > 1))
    w(
        obj + 0x18,
        "IBBhBbB",
        actor if state != 2 else 0,
        5,
        0,
        pick([-1, 1, 4]),
        k % 2,
        pick([-1, 0, 1]),
        0,
    )
    w(
        obj + 0x24,
        "fIBB",
        pick([0, 1, 2, 3, 5.25]),
        0,
        pick([0, 1, 2, 4, 8]),
        pick([0, 2]),
    )
    w(obj + 0x30, "If", 0x2B000 if k % 3 else 0, 1)
    w(0x2B018, "I", 0x2B100)
    w(0x2B100, "f", 6)
    w(actor, "I", int(state != 3))
    w(actor + 0x3B, "B", 4 if state == 4 else 5)
    w(actor + 0x14, "fff", 20, 30, 40)
    w(actor + 0x74, "B", 2 if state == 5 else pick([0, 0, 0, 1, 15]))
    w(actor + 0x84, "H", pick([6, 12, 0x101]))
    w(actor + 0x1C8, "B", k % 2)
    w(actor + 0x1D4, "I", 0x2C000 if k % 3 else 0)
    w(lookup, "IhxxI", rows, 2, groups)
    w(groups, "hxxIhxxI", 2, groups + 16, 1, groups + 18)
    w(groups + 16, "BBB", 2, 6, 12)
    for i in range(8):
        p = setup + 128 * i
        w(rows + 4 * i, "I", p)
        w(
            p,
            "IIIfIhhBBxx6fB",
            preset,
            4,
            anchors,
            pick([0, 0.5, 1, 3.5]),
            4,
            5 + i,
            5,
            pick([0, 1, 2]),
            pick([1, 2]),
            8 + i,
            5,
            3,
            1,
            2,
            3,
            4,
        )
    w(
        preset,
        "10fhhffhh8B",
        *range(1, 11),
        11,
        12,
        13,
        14,
        15,
        16,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        k % 2,
    )
    used = 0
    for i in range(4):
        w(anchors + 16 * i, "fffh", 3, 4, 5, i)
        if pick([0, 1]):
            c = 0x30000 + 0x200 * i
            used += 1
            w(obj + 0x48 + i * 24, "IIfff", c, pick([0, 2, 3]), 1, 2, 3)
            w(c + 0x34, "fff", pick([-60, 8, 60]), 7, pick([-60, 8, 60]))
            w(c + 0x164, "I", preset)
    w(obj + 0x28, "I", used)
    capture = None
    events = []
    created = 0

    def hook(cpu, pc, size, data):
        nonlocal created
        a, b, c, e = [reg(r.UC_MIPS_REG_A0 + i) for i in range(4)]
        sp = reg(r.UC_MIPS_REG_SP)
        f, g, h, i, j = [word(sp + off) for off in range(16, 36, 4)]
        if pc == 0x1518E308:
            events.append((pc, a))
            w(a + 36, "II", 0, 0)
            u.mem_write(a + 72, bytes(2400))
        elif pc in (0x1518E66C, 0x1518E6D4, 0x1516972C):
            events.append((pc, a))
            ret(0)
        elif pc == 0x150A7960:
            events.append((pc, a, b, c, e, f, g, h))
            for p, x in zip([f, g, h], [7, 9, 13]):
                w(p, "f", x)
        elif pc == 0x15143134:
            events.append((pc, a, b, c))
            w(b, "fff", 3, 12, 5)
        elif pc == 0x1513F680:
            events.append((pc, a, b, c, e, f))
        elif pc == 0x150ADA20:
            x = rng.getrandbits(32)
            events.append((pc, x))
            ret(x)
        elif pc == 0x150ADA68:
            events.append((pc,))
            fl(0.75)
        elif pc == 0x151423D8:
            events.append((pc, a))
            fl((a - 128) / 128)
        elif pc in (0x1518E524, 0x1518E5D8):
            events.append((pc, a, b, c, e, f, g, h))
            for addr, val in zip([a, b, c, e, f, g], [19, 3, 255, 12, 9, 200]):
                w(addr, "B", val)
            w(h, "H", 0x301)
        elif pc == 0x1513D524:
            events.append((pc, rd(a, 88), b, c, e, f, g, h, i, j))
            ret(0 if k % 7 == 0 else 0x31000 + created * 512)
            created += 1
        elif pc == 0x10022EC0:
            events.append((pc, a, rd(b, c)))
            u.mem_write(a, rd(b, c))
            ret(a)
        else:
            raise ValueError(pc)

    for pc in [
        0x1518E308,
        0x1518E66C,
        0x1518E6D4,
        0x1516972C,
        0x150A7960,
        0x15143134,
        0x1513F680,
        0x150ADA20,
        0x150ADA68,
        0x151423D8,
        0x1518E524,
        0x1518E5D8,
        0x1513D524,
        0x10022EC0,
    ]:
        w(pc, "II", 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - pc0) // 4),
            begin=pc0,
            end=pc0 + len(code) - 4,
        )
    u.reg_write(r.UC_MIPS_REG_A0, obj)
    u.reg_write(r.UC_MIPS_REG_SP, 0x180000)
    u.reg_write(r.UC_MIPS_REG_RA, 0x15000040)
    u.mem_write(0x17FE60, bytes([0xA5 if k % 2 else 0]) * 416)
    u.emu_start(pc0, 0x15000040, count=5000)
    assert reg(r.UC_MIPS_REG_PC) == 0x15000040 and reg(r.UC_MIPS_REG_SP) == 0x180000
    return events, rd(obj, 0x9EC), rd(0x30000, 0x1800)


def expected(slot, k, cases):
    events, actor, children = replay(slot, k, capture=cases)
    draws = [ev[1] for ev in events if ev[0] == 0x150ADA20]
    cases.extend(struct.pack("<II" + "I" * len(draws), 0, len(draws), *draws))
    out = bytearray()

    def push(*args):
        out.extend(struct.pack("<" + "I" * len(args), *args))

    def swap(data, words, halves):
        data = bytearray(data)
        for width, offs in [(4, words), (2, halves)]:
            for idx in offs:
                data[idx : idx + width] = data[idx : idx + width][::-1]
        return data

    for pc, *args in events:
        if pc in (0x1518E66C, 0x1518E6D4):
            push(1, args[0])
        elif pc in (0x1518E524, 0x1518E5D8):
            push(2)
        elif pc == 0x10022EC0:
            push(pc, args[0], len(args[1]))
        elif pc == 0x1513D524:
            spawn = swap(args[0], [8, 12, 20, 24, 52, 56, 60, 64], [2])
            push(pc, spawn[0], int.from_bytes(spawn[2:4], "little"))
            out.extend(spawn[8:28] + spawn[52:68])
            push(*spawn[68:70], *args[1:])
        else:
            push(pc, *args)
    out.extend(swap(actor[:168], [16, 24, 36, 40, *range(48, 168, 4)], [30]))
    for i in range(8):
        off = i // 4 * 4096 + i % 4 * 512
        child = swap(
            children[off : off + 360],
            [
                *range(52, 76, 4),
                88,
                *range(272, 300, 4),
                304,
                308,
                *range(320, 344, 4),
                348,
                352,
                356,
            ],
            [28, 300, 302, 316, 344, 346],
        )
        if i >= 4:
            child[312:316] = bytes(4)
            child[318:332] = bytes(14)
        out.extend(child[28:32] + child[52:76] + child[88:92] + child[272:360])
    return out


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
                Path(__file__).parent / "fixtures/attachment_emitter_1518d6e0.c"
            ).read_bytes()
        )
        for opt in ["-O0", "-O2", "-O3"]:
            cmd = native_command(opt) + [
                "-fno-strict-aliasing",
                "-Wl,--section-start=.arena=0x20000",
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
            ("spawn.alpha = 255;", "spawn.alpha = 254;"),
            ("velocity.x = 10.0f;", "velocity.x = 9.0f;"),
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
        if line.startswith("../ido/") and f" -o build/{SOURCE}.o.compact " in line
    ]
    assert args[-3] == "-o" and "-O2" in args and "-g3" in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "scene.c"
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
            struct.pack(">750I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x1BAB90:0x1BB748]
        assert struct.pack(">750I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">750I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class AttachmentEmitter(unittest.TestCase):
    def test_replay(self):
        rom = ROM.read_bytes()
        slot = rom[0x1BAB90:0x1BB748]
        self.assertEqual(struct.unpack_from(">I", rom, 0x23061C)[0], ENTRY)
        text = (C / SOURCE).read_text()
        start = text.rindex("typedef struct {", 0, text.index("} EmitterPoint1518;"))
        body = text[
            start : text.index("\n}", text.index("void func_1518D6E0(", start)) + 2
        ]
        code = compile_candidate(body)
        native(slot, body)
        coverage = set()
        calls = 0
        for k in range(2048):
            a = replay(slot, k, coverage)
            b = replay(code, k)
            assert a == b, k
            calls += len(a[0])
        expected_direct = 267
        if "finishEmitterOffset:" in body:
            expected_direct += 4
        if "releaseEmitterChild:" in body:
            expected_direct += 30
        self.assertEqual(
            sum(
                x == y
                for x, y in zip(
                    struct.unpack(">750I", code), struct.unpack(">750I", slot)
                )
            ),
            expected_direct,
        )
        self.assertEqual((calls, len(coverage)), (35394, 743))
