"""Verify the shadow pass, its IDO schedule and native display commands."""

import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15186794
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / "conker"
ROM = C / "conker.us.bin"
SOURCE = "src/game/generated_1B1600.c"
NAME = "func_15186794"


def rename(x, m):
    op = x >> 26
    assert op in (
        0,
        3,
        4,
        5,
        6,
        9,
        10,
        12,
        13,
        15,
        20,
        21,
        23,
        33,
        35,
        36,
        37,
        41,
        43,
        49,
    ), hex(x)
    for shift in (21, 16, 11) if not op else (21,) if op == 49 else (21, 16):
        r = (x >> shift) & 31
        x += (m.get(r, r) - r) << shift
    return x


def fan(w):
    # Spill count at sp+304 across the clip call, defer the reload to the vertex update.
    assert w[457] == 0x8FBF0130 and w[470] == 0x00405025 and w[484] == 0x00005025
    assert w[465] == 0x02291023 and w[485] == 0x01208825
    out = []
    for i, j in enumerate(
        [
            455,
            456,
            458,
            459,
            460,
            461,
            462,
            463,
            464,
            466,
            467,
            469,
            468,
            465,
            *range(471, 484),
            485,
            465,
        ],
        455,
    ):
        m = {9: 10, 10: 11, 11: 12, 12: 13, 13: 31, 14: 15, 15: 25, 24: 14, 25: 24}
        if i == 483:
            m[2] = 11
        x = rename(w[j], m)
        if i == 466:
            assert x & 65535 == 486 - 470
            assert x & 65535 == 483 - 467
        out.append(x)
    for i in range(484, 573):
        j = i + 2
        if i in (527, 528):
            j = 1055 - i + 2
        m = {9: 10, 10: 11, 11: 12, 12: 13, 13: 31, 14: 15, 15: 25, 24: 14, 25: 24}
        if 490 <= i < 532:
            m.update({7: 8, 8: 9, 4: 5, 5: 4})
        x = rename(w[j], m)
        if i == 571:
            assert (x & 65535) - 65536 == 460 - 574
            x += 1
        out.append(x)
    return out


def vertex(w):
    out = list(w)
    assert w[323] == 0x3C0C0100 and w[324] == w[457] and w[446] == 0xAFBF0130
    out[323] = rename(w[323], {12: 13})
    out[324] = 0  # redundant early count reload deferred to 428
    for i, j in enumerate(
        [324, 428, 430, 429, *range(431, 446), *range(447, 455)], 428
    ):
        x = w[j]
        if i != 453:
            x = rename(x, {31: 15, 14: 15, 15: 25, 24: 14, 25: 24})
        if i in (431, 435, 440):
            target = 573 if i == 440 else 583
            assert j + 1 + (x & 65535) == (575 if i == 440 else 583)
            x = (x & 0xFFFF0000) | (target - i - 1)
        out[i] = x
    out[455:573] = fan(w)
    for i, j in enumerate([457, 575, 578, 576, 577, None, 579, 580, 581, 582], 573):
        x = rename(w[j], {31: 15}) if j else 0
        if i == 581:
            assert 582 + (x & 65535) - 65536 == 436
            x += 1
        out[i] = x
    for i in range(583, 605):
        out[i] = rename(w[i], {12: 13, 24: 25, 15: 24, 25: 15})
    out[606] = rename(w[606], {25: 15})
    return out


def panel(words):
    w = list(words)
    for i in [198, 202, 211, 222, 231, 258, 283, 319, 331, 334, 627, 311, 371]:
        assert w[i] >> 26 in (35, 43) and (w[i] >> 21) & 31 == 29
        assert w[i] & 65535 == (104 if i in (311, 371) else 108)
        w[i] += 4 if i in (311, 371) else 8
    out = vertex(w)
    out[304] = w[318]
    for i in range(305, 316):
        out[i] = rename(w[i - 1], {24: 15, 15: 14, 25: 24})
    out[318] = w[315]
    out[319] = rename(w[319], {3: 4})
    out[321] = rename(w[323], {12: 13})
    out[322] = rename(w[322], {14: 25, 3: 4})
    out[323] = rename(w[347], {14: 15})
    out[324] = w[321]
    # Both branches preload the first byte of the linked actor lookup only on the taken edge.
    assert w[325] >> 26 == 4
    out[325] = rename(w[325], {14: 25}) + (16 << 26) + 1
    out[326] = out[330] = out[334] = rename(w[337], {25: 4, 14: 24})
    out[327] = rename(w[327], {15: 14, 3: 4})
    out[328] = rename(w[329], {15: 14})
    out[329] = w[330] + 1
    out[331] = rename(w[328], {24: 15})
    out[332] = w[332] - 1
    out[333] = rename(w[333], {24: 15})
    for i in (335, 336):
        out[i] = rename(w[i], {24: 14})
    for i in range(337, 347):
        out[i] = rename(w[i + 1 + (i == 346)], {15: 25, 14: 24, 24: 14})
    out[347] = rename(w[349], {24: 25})
    out[348] = rename(w[350], {15: 24, 14: 15})
    for i in range(349, 353):
        out[i] = rename(w[i + 2], {15: 24, 24: 25} if i == 349 else {}) + (i == 349)
    out[353] = rename(w[334], {25: 15})
    for i in range(354, 364):
        out[i] = rename(w[i + 1], {25: 15, 15: 24, 24: 25})
    for i in range(364, 428):
        out[i] = rename(w[326 if i == 369 else i + (i < 369)], {25: 15, 15: 24, 24: 25})
    return out


def schedule(w, refs):
    # Map the compiler's temporaries to the roles used by the panel,
    # vertex and fan models. The vertex budget comparison extends the
    # lifetime of t8 on entry and t7 on the back edge.
    w = list(w)
    outer = {15: 14, 24: 15, 25: 24, 14: 25}
    inner = {25: 15, 15: 24, 24: 25}
    for i in range(187, 688):
        if i in (188, 189, 190) or w[i] >> 26 in (3, 17, 40, 57):
            continue
        roles = inner if 437 <= i < 584 else outer
        if i in (433, 434):
            roles = {14: 25, 24: 1}
        elif i in (580, 581):
            roles = {15: 1}
        w[i] = rename(w[i], roles)
    # IDO uses xori followed by beql against zero for the 0x62 ID.
    # Retail loads the ID constant into at and compares directly.
    assert w[189:191] == [0x3B2E0062, 0x51C00004]
    w[189] = (9 << 26) | (1 << 16) | (w[189] & 0xFFFF)
    w[190] = rename(w[190], {14: 25, 0: 1})
    out = panel(w)
    dest = dict(refs)
    for i in list(dest):
        if 120 <= i // 4 < 662:
            del dest[i]

    def emit(i, j, m=None, target=None, op=None):
        x = rename(w[j], m) if m else w[j]
        if target is not None:
            assert x >> 26 in (4, 5, 17, 20, 21)
            x = (x & 0xFFFF0000) | ((target - i - 1) & 65535)
        if op != None:
            x = (x & 0x3FFFFFF) | (op << 26)
        out[i] = x
        if 4 * j in refs:
            dest[4 * i] = refs[4 * j]

    for i in range(100, 116):
        if i in (100, 101) or i >= 106:
            emit(i, i, {14: 15, 15: 24, 24: 14} if i < 114 else {14: 15, 15: 14})

    def commute(i):
        x = out[i]
        assert x >> 26 == 0 and x & 63 == 33
        out[i] = (x & ~0x3FF0000) | ((x & 0x1F0000) << 5) | ((x & 0x3E00000) >> 5)

    commute(113)
    for j in refs:
        i = j // 4
        if 304 <= i < 605:
            k = {
                305: 306,
                306: 307,
                309: 310,
                310: 311,
                431: 432,
                432: 433,
                578: 575,
            }.get(i, i)
            dest[4 * k] = refs[j]
    # Loop-carried budget address in fp. Keep geometry in s5 across both calls.
    emit(259, 259, {7: 21})
    emit(260, 260, target=622)
    emit(262, 262, {14: 25})
    emit(263, 265)
    emit(264, 266)

    def budget(i):
        emit(i, 242, {15: 30})
        emit(i + 1, 243, {15: 30}, op=9)

    def indirect(i, j):
        out[i] = rename(w[j] & 0xFFFF0000, {(w[j] >> 21) & 31: 30})
        out[i] = (out[i] & ~0x1F0000) | ((14 if i == 242 else 24) << 16)

    indirect(265, 264)
    rot = {14: 25, 15: 14, 24: 15, 25: 24, 7: 21}
    for i in range(266, 280):
        emit(i, i + 1, {} if i in (267, 270, 277, 278) else rot)
    emit(280, 282)
    for i in (282, 299):
        emit(i, 220, {4: 7, 17: 21})
    emit(283, 283, {3: 30})
    out[283] += 8
    for i in (284, 285):
        emit(i, i, {15: 14})
    for i in (286, 287):
        emit(i, i, {3: 30})
    for i, j in enumerate([290, 289, 291, 293, 292, 294, 295, 297, 296, 298, 302], 288):
        emit(i, j, {} if i in (289, 292, 295, 296, 298) else rot)
    emit(302, 299)
    emit(303, 303, target=606)
    # Eliminate branch around early pass termination and fold count advance.
    out[605] = out[606]
    for i in range(606, 621):
        emit(
            i,
            i + 3,
            {24: 25, 15: 24} if i <= 611 or i == 614 else {},
            {612: 622, 615: 623, 620: 247}.get(i),
        )
    emit(621, 248)
    emit(622, 625)
    budget(623)
    out[625] = out[624]
    dest[625 * 4] = dest.pop(624 * 4)
    emit(624, 641)
    emit(627, 627, {4: 15})
    out[627] += 8
    emit(629, 631)
    emit(630, 629, {4: 15})
    out[630] += 10 << 16
    emit(631, 630, target=139)
    emit(632, 198, {4: 25})
    out[632] += 8
    emit(633, 632, {25: 24})
    emit(634, 635, {25: 24}, 659, 4)
    emit(635, 636)
    emit(636, 640)
    emit(637, 634)
    for i in range(638, 656):
        emit(
            i,
            i + 4,
            {24: 14, 15: 25, 25: 15, 14: 24}
            if i <= 650
            else {14: 15, 15: 25, 24: 14, 25: 24},
        )
    commute(650)
    emit(656, 660)
    emit(657, 638, target=662)
    emit(658, 661)
    emit(659, 633)
    emit(660, 639)
    emit(661, 637)
    for i in (664, 667):
        emit(i, i, {24: 14})
    for i in range(676, 687):
        emit(i, i + (i >= 684), {25: 24, 24: 14, 14: 15, 15: 25})
    emit(687, 688, target=692, op=20)
    emit(688, 684)
    emit(689, 690, target=692)
    emit(690, 691)
    emit(691, 684)
    for i in (254, 281, 301):
        emit(i, i)
    # Spill the induction pointer and index once per actor. Load view on the back edge.
    emit(120, 120, {14: 15})
    emit(121, 121, {14: 15})
    emit(123, 133)
    emit(125, 125, {14: 15})
    emit(126, 123, {4: 24})
    emit(127, 127, {4: 24})
    emit(128, 134)
    emit(129, 126)
    emit(130, 198, {4: 24})
    out[130] += 8
    emit(131, 218)
    emit(132, 135)
    emit(133, 136)
    emit(134, 128)
    emit(135, 130)
    emit(136, 131, {15: 14})
    emit(137, 132, {15: 14})
    emit(138, 129)
    emit(139, 202, {4: 15})
    out[139] += 8
    emit(140, 137, {24: 25, 4: 15})
    emit(143, 141, {4: 15})
    emit(146, 145, {24: 4, 4: 15})
    emit(147, 146, {15: 24})
    emit(148, 147, {2: 3, 15: 24, 25: 5})
    emit(149, 148, {3: 25, 24: 4, 2: 3})
    emit(152, 151, {4: 15})
    emit(155, 154, {15: 24, 4: 15})
    emit(156, 155)
    emit(157, 148, {3: 14, 24: 4, 2: 3})
    emit(158, 156, {15: 24})
    emit(163, 161, {4: 15})
    emit(164, 162)
    emit(167, 167, {4: 15})
    emit(168, 220, {17: 15})
    emit(169, 138, {5: 3})
    emit(170, 169, target=178)
    emit(171, 168, {25: 24})
    emit(172, 171, {14: 25})
    emit(175, 174, {15: 14})
    for i, j, m, op in [
        (141, 139, {24: 25}, 20),
        (144, 143, {}, 20),
        (150, 149, {3: 25}, 21),
        (153, 152, {}, 21),
        (159, 157, {}, 21),
        (161, 159, {2: 3, 3: 14}, 20),
        (165, 163, {}, 20),
        (173, 172, {14: 25}, 21),
        (176, 175, {15: 14}, 21),
    ]:
        emit(i, j, m, 185, op)
        emit(i + 1, 221)
    emit(178, 177, {25: 24})
    emit(179, 178, {24: 15})
    emit(180, 179, {14: 25, 24: 15, 5: 3})
    emit(181, 180, {15: 14, 25: 24, 14: 25})
    emit(182, 181, {15: 14}, 188)
    emit(183, 182, {24: 15})
    emit(184, 221)
    emit(185, 183, target=627)
    emit(186, 184, {5: 2})
    for i in range(187, 199):
        emit(
            i,
            i - 2,
            {24: 15, 14: 25, 25: 24, 5: 3},
            {188: 197, 192: 197, 194: 627, 197: 210}.get(i),
        )
    for i in (199, 205):
        emit(i, i)
    emit(207, 207, target=211)
    emit(208, 138, {5: 3})
    emit(210, 212)
    for i in range(211, 215):
        emit(i, i + 2, {15: 14, 24: 15})
    emit(215, 184, {5: 3})
    emit(216, 219, {24: 15}, 221, 21)
    emit(217, 217)
    emit(218, 223, target=627)
    emit(219, 218)
    emit(220, 217)
    emit(221, 225, {25: 24})
    emit(222, 226, {25: 24})
    emit(223, 218)
    emit(224, 227)
    emit(225, 229)
    emit(226, 228)
    emit(227, 220)
    emit(228, 230, target=232)
    emit(229, 233)
    emit(230, 232, target=627)
    emit(231, 218)
    emit(232, 236, {14: 25})
    emit(233, 237, {14: 25})
    emit(234, 234)
    emit(235, 235)
    emit(236, 239, {14: 25}, 622)
    emit(237, 238)
    emit(238, 240)
    emit(239, 241, target=622)
    budget(240)
    indirect(242, 243)
    emit(243, 244, {15: 14})
    emit(244, 245, target=623)
    emit(245, 246)
    emit(246, 248)
    budget(247)
    emit(249, 247, {17: 4})
    for i in range(250, 254):
        emit(i, i - 1)
    return out, dest


def shadow_schedule(raw, refs):
    words = list(struct.unpack(">711I", raw))
    assert words[32] == 0xC4260024 and words[66] == 0xC4260028
    adjusted = words.copy()
    for i in (32, 66):
        assert refs[4 * i] == [("R_MIPS_LO16", ".rodata")]
        adjusted[i] += 4
    out, dest = schedule(adjusted, refs)
    rows = []

    def binding(table, i):
        if 4 * i not in table:
            return "-"
        assert len(table[4 * i]) == 1
        return ":".join(table[4 * i][0])

    for i, x in enumerate(words):
        a, b = binding(refs, i), binding(dest, i)
        if x == out[i] and a == b:
            continue
        label = next(
            note
            for stop, note in [
                (100, "viewport literal pool"),
                (139, "viewport setup"),
                (232, "actor visibility and model lookup"),
                (304, "projection loop and geometry calls"),
                (364, "linked actor split"),
                (428, "texture commands"),
                (606, "clip and fan loop"),
                (636, "pass and actor back edges"),
                (711, "viewport restore and display limit"),
            ]
            if i < stop
        )
        rows.append(
            f"generated_1B1600,func_15186794,0x{i * 4:X},0x{x:08X},0x{out[i]:08X},{a},{b},Normalize shadow {label} register allocation and scheduling,,,false"
        )
    return rows, out, dest


def replay(code, k, capture=None, coverage=None):
    import random

    from unicorn import (
        UC_ARCH_MIPS,
        UC_HOOK_CODE,
        UC_MODE_BIG_ENDIAN,
        UC_MODE_MIPS32,
        Uc,
    )
    from unicorn.mips_const import (
        UC_MIPS_REG_A0,
        UC_MIPS_REG_PC,
        UC_MIPS_REG_RA,
        UC_MIPS_REG_SP,
        UC_MIPS_REG_V0,
    )

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_map(0x15000000, 0x200000)
    entry = 0x15186794
    stop = 0x15000100
    put = u.mem_write

    def pack(p, f, *a):
        put(p, struct.pack(">" + f, *a))

    def word(p):
        return struct.unpack(">I", u.mem_read(p, 4))[0]

    def bits(v):
        return struct.unpack(">I", struct.pack(">f", v))[0]

    put(entry, code)
    calls = []
    rng = random.Random(k)
    mode = k % 16
    view = int(mode == 0)
    dl = 0x40000
    arena = 0x50000
    geom = 0x60000
    put(dl, b"\xdd" * 0x8000)
    pack(0xA737C, "2f", 0.8, 0.95)
    pack(0x8D3E0, "i", rng.choice([0, 24, 36, 48, 90, 105, 240]))
    pack(0xDE01C, "3if", 100, 60, 24, 125.0)
    pack(0xDE030, "iii", 1016, 0, 0 if mode == 4 else 1 + (k % 4))
    pack(0xB0DF0, "I", 0x20000)
    pack(0x2001E, "H", rng.choice([0, 300, 600]))
    pack(0x82FA4, "I", 1)
    pack(0xBE628, "I", 0x24000)
    pack(0xBE9C0, "B", 1)
    pack(0xBE9CC, "I", dl)
    pack(0xBEBA4, "i", 2 if mode == 5 else 3000)
    pack(0x241D0, "8h", 5, 6, 7, 8, 10, 11, 30000, 13)
    pack(0xDF088, "I", 0x35000)
    pack(0xDF0E0, "BB", rng.randrange(256) if mode == 6 else 0, 3)
    for i in range(25):
        actor = 0xCC2D0 + i * 0x32C
        if mode == 3 or (i and rng.randrange(3)):
            continue
        identity = rng.choice([0x53, 0x62, 12, 31])
        pack(actor, "IBB", 1, identity, 0)
        pack(actor + 0x14, "3f", -5.5 * i, 35.0, 0.25 + i)
        pack(actor + 0x66, "B", 16)
        pack(actor + 0x1D4, "I", 0x20000)
        pack(actor + 0x124, "B", (i + 1) % 25)
        pack(actor + 0x127, "B", rng.choice([255, 2]))
        pack(actor + 0x1C8, "B", rng.randrange(4))
        pack(actor + 0x2C8, "B", rng.randrange(2))
        if mode == 7 or i > 0:
            off = rng.choice([0, 0, 0, 0, 5, 0x65, 0x66, 0x74, 0x84, 0x95, 0x98])
            if off in (0x95, 0x98):
                pack(actor + 0x31C, "I", 0x28000 + i * 0x100)
                pack(0x28000 + i * 0x100 + off, "B", 1)
            elif off == 0x84:
                pack(actor + off, "H", 0x2D8)
            elif off:
                pack(actor + off, "B", i + 1 if off == 0x65 else 1)
        pack(0xC48F0 + 4 * identity, "I", 0 if mode == 8 else 1)
    pack(0xC48F0 + 4 * 100, "I", 0 if mode == 8 else 1)
    if k in (269, 270, 271):
        owner = 0xCC2D0
        other = owner + 0x32C
        pack(owner + 4, "B", 0x62 if k == 270 else 0x53)
        pack(owner + 0x127, "B", 255)
        pack(owner + 0x2C8, "B", 0)
        pack(other, "I", 0)
        pack(other + 0x65, "B", 1)
        pack(other + 0x127, "B", 255 if k == 271 else 2)
        pack(0xC48F0 + 4 * (0x62 if k == 270 else 0x53), "I", 1)

    def take(*items):
        if capture is not None:
            capture.extend(struct.pack(f"<{len(items)}I", *items))

    def read(addr, n=1):
        return int.from_bytes(u.mem_read(addr, n), "big")

    take(word(0x8D3E0), read(0xDF0E0), read(0x2001E, 2))
    for i in range(25):
        p = 0xCC2D0 + i * 0x32C
        take(
            word(p),
            *[read(p + x) for x in (4, 5, 0x65, 0x66, 0x74)],
            read(p + 0x84, 2),
            *[read(p + x) for x in (0x124, 0x127, 0x1C8, 0x2C8)],
            bool(word(p + 0x31C)),
            read(0x28095 + 256 * i),
            read(0x28098 + 256 * i),
        )
    clips = 0

    def hook(cpu, pc, n, user):
        nonlocal clips
        sp = cpu.reg_read(UC_MIPS_REG_SP)
        a, b, c, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        f, g, h = [word(sp + 16 + i * 4) for i in range(3)]
        event = (pc, a)
        result = 0
        if pc == 0x10003C40:
            event = (pc, a, b, c, e)
            result = (
                0
                if (b == 3 and mode == 1 or b == 2 and mode == 2)
                else (arena if b == 3 else geom)
            )
        elif pc == 0x10022EC0:
            event = (pc, a, b, c)
            put(a & 0x1FFFFF, bytes(cpu.mem_read(b, c)))
            result = a
        elif pc == 0x150849CC:
            pack(b, "I", 13)
            result = 100
        elif pc == 0x1503DA9C:
            event = (pc, a, b, c, e)
        elif pc == 0x15184DF0:
            event = (pc, a, b)
            for addr, v in zip((c, e, f), (1.5, 2.5, 3.5)):
                pack(addr, "f", v)
            result = int(mode != 9)
        elif pc == 0x15184368:
            event = (pc, a, b, c, e, f, g)
            result = bits(0 if mode == 10 else 0.25 + b)
        elif pc == 0x1518652C:
            event = (pc, a, b, c, e, f, g)
            result = 0 if mode == 11 else rng.choice([3, 6, 9])
            take(result)
        elif pc == 0x151873E4:
            event = (pc, a, b, c, e, f, g, h)
            result = h
        elif pc == 0x15184FA4:
            event = (pc, a, b, c, e)
            result = a + 8
        elif pc == 0x15185F24:
            event = (pc, a, b, c, e, g)
            assert g in (0, 1)
            sizes = [0] * 4
            if mode != 12:
                sizes[0] = rng.choice([3, 4, 5, 6, 7, 8, 9, 10, 12])
                if g:
                    sizes[1:] = [rng.randrange(3, 6) for _ in range(3)]
            offsets = [0]
            for size in sizes:
                offsets.append(offsets[-1] + size)
            pack(f, "5I", *offsets)
            take(g, *offsets)
            clips += 1
            result = offsets[-1]
        elif pc == 0x1510B7B4:
            event = (pc, a, b)
            result = a + 8
        calls.append(event)
        cpu.reg_write(UC_MIPS_REG_V0, result)

    for pc in (
        0x10003C40,
        0x10004074,
        0x10022EC0,
        0x150849CC,
        0x1503DA9C,
        0x15184DF0,
        0x15184368,
        0x1518652C,
        0x151873E4,
        0x15184FA4,
        0x15185F24,
        0x1510B7B4,
    ):
        put(
            pc,
            (bytes.fromhex("44820000") if pc == 0x15184368 else b"")
            + bytes.fromhex("03e0000800000000"),
        )
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    u.reg_write(UC_MIPS_REG_A0, dl)
    u.reg_write(UC_MIPS_REG_A0 + 1, view)
    u.reg_write(UC_MIPS_REG_RA, stop)
    u.reg_write(UC_MIPS_REG_SP, 0x180000)
    if coverage is not None:
        u.hook_add(
            UC_HOOK_CODE,
            lambda cpu, pc, n, data: coverage.add((pc - entry) // 4),
            begin=entry,
            end=entry + len(code) - 4,
        )
    u.emu_start(entry, stop, count=100000)
    assert u.reg_read(UC_MIPS_REG_PC) == stop and u.reg_read(UC_MIPS_REG_SP) == 0x180000
    return (
        calls,
        u.reg_read(UC_MIPS_REG_V0),
        word(0x8D3E0),
        word(0xDE028),
        word(0xDF0E0),
        word(0x2001C),
        bytes(u.mem_read(0xDF090, 16)),
        bytes(u.mem_read(dl, 0x8000)),
    )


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
        src = Path(tmp) / "shadow.c"
        obj = src.with_suffix(".o")
        src.write_text(text)
        subprocess.run(args[:-3] + ["-o", str(obj), str(src)], cwd=C, check=True)
        raw, refs = payload(obj, NAME)
    elf = (C / "build/conker.us.elf").read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY
    symbols[".rodata"] = 0x800A7358
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        rows, adjusted, reloc = shadow_schedule(raw, refs)
        symbols[".rodata"] = 0x800A7354
        ledger = (C / "retail_word_patches.us.csv").read_text().splitlines()
        assert [line for line in ledger if f",{NAME}," in line] == rows
        adjusted = bound_blob(
            struct.pack(">711I", *adjusted), reloc, symbols, elf_order=True
        )
        retail = ROM.read_bytes()[0x1B3C44:0x1B4760]
        assert struct.pack(">711I", *adjusted) == retail
        padded, bindings = payload(C / ("build/" + SOURCE + ".o"), NAME)
        assert (
            struct.pack(">711I", *bound_blob(padded, bindings, symbols, elf_order=True))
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
class ShadowPass(unittest.TestCase):
    def test_shadow_pass(self):
        rom = ROM.read_bytes()
        slot = rom[0x1B3C44:0x1B4760]
        self.assertEqual(
            struct.unpack_from(">I", rom, 0x46C0C)[0],
            0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF),
        )
        text = (C / SOURCE).read_text()
        start = text.index("extern s32 D_8008D3E0, D_800DE01C,")
        body = text[
            start : text.index("#undef SHADOW_VIEWPORT", start)
            + len("#undef SHADOW_VIEWPORT")
        ]
        direct = compile_candidate(body)
        self.assertEqual(
            sum(direct[i:i+4] == slot[i:i+4] for i in range(0, len(slot), 4)), 232
        )
        negative = compile_candidate(body.replace(">> 10;", ">> 16;"), body)
        self.assertNotEqual(replay(slot, 3), replay(negative, 3))
        # Seed 15 distinguishes the actor ID exception. Seed 5 reaches
        # both budget tests and catches a changed total register.
        for index, mask, seed in ((189, 1, 15), (433, 1 << 21, 5), (580, 1 << 21, 5)):
            with self.subTest(word=index):
                changed = bytearray(direct)
                word, = struct.unpack_from(">I", direct, index * 4)
                struct.pack_into(">I", changed, index * 4, word ^ mask)
                self.assertNotEqual(replay(slot, seed), replay(bytes(changed), seed))
        capture = bytearray()
        refs = []
        coverage = set()
        for k in range(272):
            result = replay(slot, k, capture, coverage)
            self.assertEqual(replay(direct, k), result, k)
            events, ret, budget, level, mask, config, vp, dl = result
            if k >= 269:
                self.assertEqual(
                    next(ev[-1] for ev in events if ev[0] == 0x15185F24), int(k == 269)
                )
            refs.append(
                (
                    ret,
                    budget,
                    level,
                    mask >> 24,
                    (mask >> 16) & 255,
                    config & 65535,
                    struct.unpack_from(">H", vp, 12)[0],
                    *struct.unpack(">8192I", dl),
                )
            )
        self.assertEqual(
            set(range(711)) - coverage,
            {61, 62, 63, 187, 196, 209, 220, 334, 363, 691, 696},
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "scenes272.bin").write_bytes(capture)
            (folder / "candidate.h").write_text(body)
            fixture = Path(__file__).parent / "fixtures/shadow_pass_15186794.c"
            for opt in ("-O0", "-O2", "-O3"):
                exe = folder / "test"
                subprocess.run(
                    native_command(opt)
                    + ["-I", tmp, "-Wa,-I," + tmp, str(fixture), "-o", str(exe)],
                    check=True,
                    cwd=ROOT,
                )
                data = subprocess.check_output([exe])
                self.assertEqual(len(data), 272 * 8199 * 4)
                for k, ref in enumerate(refs):
                    self.assertEqual(
                        struct.unpack_from("<8199I", data, k * 8199 * 4), ref, (opt, k)
                    )
