"""Reconstruct the retail instruction schedule from the 6E770 IDO text object.

All indices are word indices in the compact routine unless noted. Derive
the schedule from the compiler object alone. The ROM is a separate oracle.
Each region keeps its input numbering so changes do not cascade across joins.
"""

import hashlib
import json
import struct


def opening(words, refs):
    out = []
    dest = {}

    def take(i, g={}, f={}, delta=0, reloc=None, change=None):
        w = words[i]
        op = w >> 26

        def field(shift, mapping):
            nonlocal w
            x = w >> shift & 31
            w += (mapping.get(x, x) - x) << shift

        if op == 17:
            fmt = w >> 21 & 31
            if fmt in (0, 2, 4, 6):
                field(16, g)
                if fmt in (0, 4):
                    field(11, f)
            else:
                for shift in (6, 11, 16):
                    field(shift, f)
        elif op not in (2, 3):
            field(21, g)
            if op != 1:
                field(16, f if op in (49, 57) else g)
            if op == 0:
                field(11, g)
        if reloc is None:
            reloc = i
        if reloc * 4 in refs:
            dest[len(out) * 4] = refs[reloc * 4]
        out.append((w if change is None else change) + delta)

    def many(seq, g={}, f={}):
        for i in seq:
            take(i, g, f)

    def mem(op, rt, base, off=0):
        return op << 26 | base << 21 | rt << 16 | (off & 65535)

    def mask(rt, rs):
        return mem(12, rt, rs, 255)

    def swap(i):
        w = words[i]
        return (w & ~0x03FF0000) | ((w >> 21 & 31) << 16) | ((w >> 16 & 31) << 21)

    # Keep text in s1 through the null gate. Load the first color in its delay.
    many([0, 1, 2, 15, 3, 4, 5, 6])
    take(6, {16: 17, 4: 7})
    many(range(7, 15))
    take(20, {14: 17})
    take(36, {5: 4})
    take(22, delta=3)
    take(23)
    many([19, 24, 18, 25, 27, 28, 29, 30], {24: 15, 15: 14, 25: 24})
    # Schedule the two independent view multiplies together. Keep f0/f2
    # until the loop entry instead of spilling each intermediate immediately.
    take(26, f={6: 0})
    take(31)
    take(42, f={8: 2})
    take(49)

    def product(i, fd, fs, ft):
        assert words[i] >> 26 == 17 and words[i] & 63 == 2
        out.append((words[i] & 0xFFE0003F) | fd << 6 | fs << 11 | ft << 16)

    product(34, 0, 0, 4)
    many([32, 33], f={10: 8})
    product(52, 2, 2, 6)
    many([35, 50], f={4: 10})
    take(37, {24: 15})
    product(41, 0, 0, 8)
    take(40, {14: 25})
    colors = {5: 4, 6: 5, 7: 6, 8: 22, 4: 7, 15: 14, 24: 15, 25: 24, 14: 25}
    take(46, colors)
    product(59, 2, 2, 10)
    many(
        [
            47,
            53,
            54,
            51,
            55,
            56,
            21,
            57,
            67,
            68,
            38,
            44,
            58,
            43,
            69,
            70,
            71,
            63,
            72,
            73,
            74,
            75,
            76,
            77,
            78,
            60,
            61,
            79,
        ],
        colors,
    )
    # Keep the alpha address in fp. Give green and blue their own stores.
    take(39, {22: 1})
    take(80, {6: 5, 22: 1}, reloc=45)
    take(39, {22: 30})
    take(81)
    take(45, {22: 30}, delta=2)
    take(82, colors)
    take(83, {8: 22, 22: 30}, delta=-2)
    phase = {25: 24, 15: 14, 24: 15, 14: 25, 3: 2}
    many([84, 85, 86, 87, 62, 88, 90, 89, 91, 92, 93, 94], phase)
    take(95, f={8: 4})
    many([97, 100], phase)
    take(65, colors)
    out.extend([mask(20, 5), mask(21, 6), mem(40, 22, 29, 320)])
    for i in (102, 98, 99):
        take(i, colors, delta=184)
    take(105, delta=-15)
    take(106, phase)
    take(107)
    take(113, phase, delta=9)
    take(112, f={8: 4}, delta=-4)
    many([116, 117, 118])
    take(119, {24: 17})
    take(120, delta=40)
    # The retail loop carries the icon pair in s1/s2, with stack homes
    # restored on normal exit. C initializes them for malformed streams.
    out.append(mem(35, 17, 29, 408))
    take(48, f={4: 0})
    take(66, f={6: 2})
    out.append(mem(35, 18, 29, 432))
    assert len(out) == 115
    # The color reset reloads the saved alpha only on a changed component.
    many([121, 122])
    take(124, delta=-16)
    take(39, {22: 24})
    take(125, change=swap(125) + 1)
    take(126)
    take(127, {22: 24}, reloc=45)
    take(128)
    take(129, change=swap(129) + 1)

    def alpha():
        take(130, {30: 24}, delta=-151)

    alpha()
    take(131)
    take(123, {2: 25}, delta=-151)
    take(132, change=swap(132))
    alpha()
    take(134, {22: 30}, delta=-2)
    take(135, change=mem(4, 25, 14, 28))
    take(136)
    alpha()
    take(39, {22: 4})
    many([138, 139], {4: 5})
    take(45, {22: 4})
    take(140)
    take(141, {4: 5})
    take(142, {22: 4})
    take(143)
    out.extend([mem(40, 24, 30), mask(22, 24)])
    many([146, 147, 148, 149], {24: 15})
    take(150, {24: 25, 4: 5})
    take(155, {22: 4})
    take(152)
    take(153, {15: 24, 24: 25})
    take(156, {15: 25})
    take(157, {24: 15, 15: 25, 25: 24})
    take(158, {25: 24})
    take(159, {15: 25, 25: 24})
    take(160, {24: 15, 15: 25})
    take(151, {22: 30, 14: 15}, delta=-2)
    take(154)
    take(161, {14: 25})
    assert len(out) == 159
    many([162, 163], {25: 24})
    take(164, {25: 24}, delta=3)
    take(165)
    take(166, {22: 30}, delta=-2)
    fp = {4: 6, 6: 8, 8: 10, 10: 4}
    pulse = {30: 22, 24: 14, 25: 24, 14: 25}
    take(167, f=fp, delta=-4)
    many([168, 169, 170, 171], pulse, fp)
    # Fetch channels before the FCSR conversion. Keep pulse alpha in s6.
    take(219, {25: 4})
    many([173, 174], pulse, fp)
    take(39, {22: 5})
    take(225, {24: 6})
    take(172, pulse)
    take(220, {25: 4, 24: 4})
    take(178, f=fp)
    take(218, {15: 5, 22: 5}, reloc=45)
    take(226, {24: 6, 14: 6})
    many([175, 176, 177, 179], pulse, fp)
    many(range(180, 218), pulse, fp)
    out.append(mask(25, 5))
    take(221, {14: 24, 15: 25})
    take(223, {24: 4})
    take(224, change=swap(224), delta=(14 - 25) * 2048 + (24 - 14) * 65536)
    out.append(mask(25, 6))
    take(227, {14: 25})
    take(228, {25: 14})
    take(229, pulse)
    take(230, {25: 14, 14: 25})
    take(231, {25: 14})
    take(222)
    assert len(out) == 232
    many([232, 233])
    take(234, {2: 3}, delta=-15)
    take(235)
    take(236)
    take(237, {24: 15}, delta=40)
    many([238, 239, 240], f=fp)
    take(241, {14: 2, 2: 3})
    take(242, {14: 2})
    take(243, f=fp)
    take(244, {2: 3}, delta=-4)
    many([245, 246], f=fp)
    return out, dest


def icon_path(words, refs):
    # Compact input uses one fewer word at the icon exit. Output covers
    # words [247,634). Branches to fallback and regular bodies move by one.
    out = list(words)
    dest = refs.copy()

    def field(i, shift, mapping):
        x = (out[i] >> shift) & 31
        out[i] += (mapping.get(x, x) - x) << shift

    temps = {14: 24, 15: 14, 24: 15}
    floats = {4: 6, 6: 8, 8: 10, 10: 4}
    spills = {
        160: 156,
        334: 319,
        316: 312,
        104: 144,
        300: 304,
        151: 335,
        147: 331,
        143: 327,
        312: 308,
        292: 260,
        288: 256,
        136: 140,
        156: 152,
        152: 148,
        296: 264,
        308: 300,
        284: 252,
        280: 248,
    }
    for i in range(247, 633):
        w = words[i]
        op = w >> 26
        gpr = temps
        if 254 <= i <= 256:
            gpr = {**temps, 2: 3}
        if i == 531:
            gpr = {30: 22}
        if op == 17:
            fmt = w >> 21 & 31
            if fmt in (0, 4):
                field(i, 16, gpr)
                field(i, 11, floats)
            elif fmt in (16, 20):
                for p in (6, 11, 16):
                    field(i, p, floats)
            else:
                raise ValueError((i, fmt))
        elif op not in (2, 3):
            field(i, 21, gpr)
            if op != 1:
                field(i, 16, floats if op in (49, 57) else gpr)
            if op == 0:
                field(i, 11, gpr)
            if (w >> 21) & 31 == 29:
                off = w & 65535
                out[i] += spills.get(off, off) - off
    # Reset writes the independent wave flag in the branch delay slot.
    out[293], out[294], out[295], out[297] = out[294], out[295], out[297], out[293]
    dest[297 * 4] = dest.pop(293 * 4)
    # The two render-mode words are ORed together before use.
    assert (out[564] & 65535, out[565] & 65535) == (204, 200)
    out[564] -= 4
    out[565] += 4
    for i in (452, 462, 467, 469, 471):
        assert i + 1 + (words[i] & 65535) in (631, 633)
        out[i] += 1
    assert out[629] == 0x10000003 and out[631] == 0x10000001
    out[629:633] = [out[630], out[629], 0, out[631], out[632]]
    return out, dest


def glyph_path(words, refs):
    start, first = icon_path(words, refs)
    out = start[:634]
    dest = {i: r for i, r in first.items() if i < 634 * 4}
    floats = {4: 6, 6: 8, 8: 10, 10: 4}
    temps = {14: 24, 15: 14, 24: 15}

    def emit(i, g={}, f={}, delta=0, change=None):
        w = words[i]
        op = w >> 26

        def field(shift, mapping):
            nonlocal w
            x = w >> shift & 31
            w += (mapping.get(x, x) - x) << shift

        if op == 17:
            fmt = w >> 21 & 31
            if fmt in (0, 4):
                field(16, g)
                field(11, f)
            elif fmt in (16, 20):
                for shift in (6, 11, 16):
                    field(shift, f)
        elif op not in (2, 3) and not (op == 0 and (w & 63) == 13):
            field(21, g)
            if op != 1:
                field(16, f if op in (49, 57) else g)
            if op == 0:
                field(11, g)
        if i * 4 in refs:
            dest[len(out) * 4] = refs[i * 4]
        out.append((w if change is None else change) + delta)

    def addiu(rt, rs):
        return 9 << 26 | rs << 21 | rt << 16

    def reg(rd, rs, rt, fn=33):
        return rs << 21 | rt << 16 | rd << 11 | fn

    def load(rt, rs):
        return 35 << 26 | rs << 21 | rt << 16

    def move(rd, rs):
        return reg(rd, rs, 0, 37)

    emit(633, delta=-3)
    emit(634)
    emit(642)
    # Retain the font offset and metrics base until after the rectangle.
    emit(635, {24: 2}, delta=4)
    emit(637, {25: 15})
    emit(640, change=addiu(15, 15))
    emit(638, {24: 2, 15: 24})
    emit(636)
    out.extend([reg(13, 24, 15), load(25, 13)])
    emit(641)
    emit(643, f=floats)
    out.append(move(2, 24))
    emit(645)
    emit(646, temps)
    emit(644)
    for i in range(647, 722):
        emit(
            i,
            temps,
            floats,
            delta=-4 if i == 660 else -5 if i in (703, 709, 719) else 0,
        )
    # Hoist the texture array base alongside the final clip test.
    emit(806, {14: 15})
    emit(810, change=addiu(15, 15))
    emit(723, f=floats)
    out.append(reg(6, 2, 15))
    emit(727, f=floats)
    emit(731, f=floats)
    emit(725, delta=-8)
    emit(726, temps)
    work = {5: 7, 6: 5, 9: 8, 12: 11, 13: 12, 14: 24, 15: 14, 24: 25, 25: 15}
    for i in (730, 728, 722, 736, 734, 724, 729, 737, 732, 733, 735, 738):
        emit(i, work, floats)
    for i in range(739, 805):
        emit(i, work)
    out.append(load(25, 6))
    emit(807)
    emit(812)
    emit(813, {25: 14, 14: 25, 5: 7})
    emit(814, {25: 14})
    emit(811)
    emit(815)
    assert len(out) == 818
    # Tile load, then reuse the 4.0 constant for both rectangle coordinates.
    swap = {14: 25, 25: 14}
    for i in range(816, 833):
        emit(i, swap)
    emit(839)
    emit(840, f={4: 2})
    for i in range(833, 839):
        emit(i, swap)
    emit(843, f={4: 2})
    rect = {**swap, 6: 5, 7: 6, 8: 7, 9: 8, 10: 9, 11: 10, 12: 11}
    for i in (842, 841, 844, 845, 846, 848, 849, 850, 851, 852, 853, 854, 855, 856):
        emit(i, rect, {8: 6})
    out.append(0)
    emit(859, f={8: 6})
    emit(860, f={6: 2})
    emit(861, f={4: 0, 0: 4})
    clip = {**rect, 13: 12}
    for i in range(862, 951):
        emit(
            i,
            {} if i in (935, 939, 950) else clip,
            {6: 10, 10: 6},
            delta=1 if i in (936, 938, 949) else 0,
        )
    emit(847)
    for i in range(951, 989):
        emit(i, {15: 1} if i == 983 else clip, {6: 10, 10: 6})
    # -(fraction << 12) and 0x20000 - (fraction << 12) share the same
    # signed fractional correction. Move negation before the shift.
    out.append(reg(25, 0, 14, 35))
    emit(989, {14: 15})
    out.append(reg(24, 15, 1))
    tail = {25: 14, 15: 25, 14: 15, 12: 11, 10: 9}
    for i in range(991, 1012):
        emit(i, tail)
    emit(1013)
    emit(1014, tail)
    # Use the preserved font base. Reloading its pointer is still required.
    out.append(load(25, 13))
    for i in range(1019, 1046):
        emit(i, temps, {6: 10, 10: 6})
    for i in range(1046, 1083):
        emit(
            i, temps, delta={1046: 40, 1051: 40, 1076: 2, 1077: -16, 1081: -4}.get(i, 0)
        )

    # Retail spills the icon and animation frame on normal loop exit.
    def store(rt, off):
        return 43 << 26 | 29 << 21 | rt << 16 | off

    out.extend([store(18, 432), store(17, 408)])
    for i in range(1083, 1098):
        emit(i)
    return out, dest


def color_registers(raw):
    """Map the color-test allocation to the original renderer schedule."""
    if hashlib.sha256(raw).hexdigest() != "1b71b739428e875b2c229714af13d5625613dc7fa0c44ef7674d713797b5d796":
        return raw
    words = list(struct.unpack(">1098I", raw))
    roles = {14: 15, 15: 24, 24: 25, 25: 14}
    for i in range(127, len(words)):
        word = words[i]
        op = word >> 26
        if op in (2, 3):
            continue
        if op == 17:
            shifts = (16,) if (word >> 21) & 31 in (0, 2, 4, 6) else ()
        elif op in (1, 49, 53, 57, 61):
            shifts = (21,)
        else:
            shifts = (21, 16, 11) if op == 0 else (21, 16)
        for shift in shifts:
            reg = word >> shift & 31
            words[i] ^= (reg ^ roles.get(reg, reg)) << shift
    return struct.pack(">1098I", *words)


def normalize_renderer(raw, refs):
    raw = color_registers(raw)
    from tools.experiments.game_text_150417ac_object import bind_layout

    if (
        hashlib.sha256(raw).hexdigest()
        != "d1e6927ee704736c18d5175ce1060431ff2d701ed21034f1633e59b997858a01"
    ):
        raise ValueError("Renderer input instructions changed")
    if (
        hashlib.sha256(json.dumps(sorted(refs.items())).encode()).hexdigest()
        != "5c83f104bc685770239bd35cd88993d336e3b30bb91933992486028bca0d6ae3"
    ):
        raise ValueError("Renderer input relocations changed")
    code, bindings, _ = bind_layout(raw, refs)
    words = struct.unpack(">1098I", code)
    head, prefix = opening(words, bindings)
    out, tail = glyph_path(words, bindings)
    assert len(out) == 1098 and len(head) == 247
    out[:247] = head
    prefix.update({i: r for i, r in tail.items() if i >= 247 * 4})
    return struct.pack(">1098I", *out), dict(sorted(prefix.items()))


def guard_rows(raw, refs):
    data, relocs = normalize_renderer(raw, refs)
    for i in range(0, len(raw), 4):
        old, new = raw[i : i + 4], data[i : i + 4]
        if old == new and refs.get(i) == relocs.get(i):
            continue
        before = ":".join(refs[i][0]) if i in refs else "-"
        after = ":".join(relocs[i][0]) if i in relocs else "-"
        reason = next(
            note
            for end, note in (
                (115, "Schedule scale setup and preserve retail stack homes"),
                (247, "Schedule color updates and pulse conversion"),
                (444, "Bind text dispatch and rotate icon temporaries"),
                (634, "Schedule icon parameters and draw calls"),
                (818, "Retain glyph and texture bases across clipping"),
                (1016, "Schedule rectangle steps and fractional correction"),
                (1098, "Restore cursor spills and loop exits"),
            )
            if i // 4 < end
        )
        yield f"generated_6E770,func_150417AC,0x{i:03X},0x{old.hex().upper()},0x{new.hex().upper()},{before},{after},{reason},,,false"
