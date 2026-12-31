"""Derive billboard guard fields from the compact IDO object without a ROM."""

import struct


def schedule(raw):
    w = list(struct.unpack(">576I", raw))
    order = list(range(576))
    order[82:84] = [83, 82]
    # Clamp the dot product with a likely branch. Duplicate the zero and
    # weight reload in the delay slots before the visibility test.
    order[172:211] = [
        172,
        *range(174, 185),
        186,
        187,
        185,
        189,
        194,
        192,
        197,
        188,
        196,
        190,
        199,
        193,
        200,
        191,
        195,
        173,
        201,
        173,
        202,
        203,
        204,
        209,
        206,
        207,
        208,
        209,
        210,
    ]
    order[240], order[260], order[261] = 260, 261, 240
    # Projection failure already returned. Its redundant depth initialization
    # gives way to a second constant load on the visibility join.
    order[321:339] = [*range(322, 339), 347]
    assert len(order) == 576

    def fields(i):
        op = w[i] >> 26
        fmt = w[i] >> 21 & 31
        if op == 17:
            if fmt in (0, 4):
                return [16], [11]
            if fmt == 8:
                return [], []
            return [], [6, 11, 16]
        if op in (49, 57):
            return [21], [16]
        if op in (2, 3):
            return [], []
        return ([21, 16, 11] if op == 0 else [21, 16]), []

    def rename(indices, g={}, f={}):
        for i in indices:
            for shifts, m in zip(fields(i), (g, f)):
                for s in shifts:
                    r = w[i] >> s & 31
                    w[i] += (m.get(r, r) - r) << s

    def fp(i, *regs):
        shifts = fields(i)[1]
        assert len(shifts) == len(regs), i
        for r, s in zip(regs, shifts):
            w[i] += (r - (w[i] >> s & 31)) << s

    def swap(i, a=11, b=16):
        v = ((w[i] >> a) ^ (w[i] >> b)) & 31
        w[i] ^= (v << a) | (v << b)

    rename([12, 14], {10: 11})
    rename(range(25, 42), {11: 12, 12: 10, 14: 15, 15: 14})
    rename(range(51, 55), {10: 11, 25: 11})
    rename(range(82, 85), {11: 25})
    rename([96, 99], {14: 10})
    rename([119, 120], {24: 14})
    rename([168, 169], {10: 24})
    for i in range(39, 116):
        if w[i] >> 26 in (35, 43) and w[i] >> 21 & 31 == 29:
            v = w[i] & 65535
            w[i] += {60: 64, 64: 72, 68: 76, 72: 80, 76: 84}.get(v, v) - v
    for i in (143, 144):
        w[i] -= 4
    rename(
        [*range(55, 74), *range(122, 168), *range(172, 189)], f={4: 10, 10: 8, 8: 4, 2: 14, 14: 12, 12: 2}
    )
    for i in (158, 162, 166):
        swap(i)
    fp(189, 2, 6, 14)
    fp(194, 6)
    fp(192, 18, 10, 16)
    fp(197, 10, 2, 6)
    fp(190, 8)
    fp(199, 8, 18, 4)
    fp(200, 6, 10, 8)
    fp(191, 10)
    fp(195, 8, 10, 4)
    swap(195)
    fp(173, 4)
    fp(201, 0, 8, 6)
    swap(201)
    fp(202, 0, 0, 4)
    fp(203, 0)
    w[204] += 0x20001
    fp(209, 6)
    fp(211, 0, 6, 8)
    rename([215, 216, 217], {25: 11, 11: 25})
    rename(range(234, 334), {14: 10, 10: 24, 24: 14, 25: 11, 11: 25})
    fp(234, 10, 4, 4)
    fp(235, 6)
    fp(236, 2)
    fp(238, 8, 6, 6)
    fp(241, 4, 2, 2)
    fp(242, 10)
    for i in (242, 245, 350, 351):
        w[i] -= 116
    fp(246, 6, 4, 10)
    swap(246)
    fp(248, 0, 6, 8)
    rename([*range(251, 256), *range(281, 309)], f={4: 6, 6: 4})
    swap(308)
    fp(309, 4, 8, 0)
    fp(311, 10, 6, 4)
    swap(311)
    fp(312, 4, 10, 8)
    fp(313, 6, 4, 0)
    fp(314, 6)
    w[315] -= 1
    for i in (316, 322):
        w[i] -= 10
    rename([318, 319], {13: 14, 14: 13})
    rename(range(334, 339), {14: 12, 11: 25, 12: 15, 15: 14})
    rename(range(340, 347), {24: 13, 13: 24, 10: 11})
    w[329] += 1
    w[337] += 1
    order[336:338] = [338, 337]
    rename(
        range(541, 568),
        {5: 3, 10: 11, 15: 14, 11: 10, 12: 15, 3: 4, 14: 13, 24: 12, 13: 24},
        {6: 4, 10: 6, 4: 10},
    )
    swap(564, 16, 21)
    # Same arithmetic DAG, retain center X/Z in f16/f18. Reschedule spills.
    order[348:428] = [
        348,
        349,
        350,
        351,
        352,
        354,
        357,
        358,
        356,
        353,
        359,
        360,
        361,
        363,
        355,
        365,
        428,
        367,
        390,
        364,
        362,
        366,
        370,
        369,
        368,
        372,
        373,
        374,
        375,
        378,
        412,
        376,
        379,
        381,
        380,
        383,
        371,
        382,
        361,
        387,
        386,
        384,
        389,
        410,
        391,
        392,
        395,
        397,
        398,
        399,
        371,
        402,
        403,
        405,
        407,
        409,
        411,
        394,
        414,
        415,
        398,
        429,
        418,
        420,
        410,
        413,
        416,
        417,
        410,
        419,
        428,
        421,
        422,
        423,
        428,
        431,
        420,
        422,
        434,
        435,
    ]
    assert len(order) == 576
    # Vertex winding and output stores
    order[428:541] = [
        437,
        438,
        442,
        443,
        444,
        445,
        426,
        446,
        448,
        439,
        447,
        449,
        450,
        451,
        452,
        453,
        454,
        455,
        375,
        422,
        458,
        425,
        428,
        427,
        428,
        433,
        420,
        436,
        456,
        459,
        460,
        461,
        462,
        463,
        464,
        466,
        469,
        422,
        465,
        471,
        468,
        473,
        474,
        472,
        476,
        477,
        478,
        479,
        480,
        481,
        456,
        422,
        483,
        465,
        475,
        484,
        486,
        487,
        488,
        489,
        490,
        491,
        422,
        493,
        440,
        495,
        485,
        496,
        494,
        497,
        498,
        499,
        500,
        501,
        502,
        503,
        504,
        506,
        507,
        508,
        509,
        422,
        456,
        511,
        441,
        505,
        513,
        512,
        522,
        514,
        526,
        515,
        516,
        517,
        518,
        527,
        519,
        521,
        523,
        524,
        529,
        530,
        531,
        456,
        533,
        525,
        534,
        535,
        536,
        537,
        538,
        539,
        540,
    ]
    assert len(order) == 576
    # IDO now forms sideX before upZ. Map those independent geometry
    # instructions to the source indices used by the corner schedule.
    axes = (431, 429, 424, 432, 426, 425, 434, 427, 428, 435, 430, 433, 437, 436)
    order = [axes[i - 424] if 424 <= i < 438 else i for i in order]
    out = [w[i] for i in order]
    w = out
    # physical stack slots by lifetime
    for offset, uses in {
        40: [378, 391, 398, 416],
        44: [384, 412],
        72: [386, 414],
        212: [408, 434],
        80: [410],
        160: [411, 420, 447],
        48: [424, 425, 465, 490],
        76: [426, 427, 466, 481],
        60: [441, 501],
        56: [454, 479, 509],
        68: [455, 456, 478, 510, 531],
    }.items():
        for i in uses:
            assert w[i] >> 26 in (49, 57) and w[i] >> 21 & 31 == 29, i
            w[i] += offset - (w[i] & 65535)
    for i in (374, 375, 379, 380, 385, 389, 417, 419, 449, 440):
        swap(i)

    # FPR lifetimes by destination and operand
    def assign(start, seq):
        for i, item in enumerate(seq.split(), start):
            if item != "-":
                fp(i, *map(int, item.split(",")))

    assign(348, "4 6 10 8 14,4,6 - 4 - 0,10,8 10 - 0,0,0 14 8,10,14 10 6,8,4")
    assign(364, "- 8,10,6 8 4 12 10,4,12 4 6,10,8 10 2,12,6 6,2,10 16,4,6 6 4 8 8,2,6")
    assign(380, "4,4,8 4 4 8 10 10,2,4 14 2 12 18,8,10 10 8 10,10,2 10,10,8 10,2,10 10,10,12")
    assign(396, "10 14 6 6 6,6,14 6,6,8 8,14,6 6,8,12 8 12,4,0 - 8,8,0 6 10,10,8 8 10")
    assign(412, "10 2,10,0 10 8,8,10 10 14,6,8 - 6,2,10 10 8,6,14 - 6,12,10 8 8 6 4")
    assign(428, "10,8,4 6,10,16 8,6,0 8 - - 4 6 - 10,4,0 4 8,10,6 10,8,4 8 6,10,0 6")
    assign(446, "8 6 - 4,12,8 - 10,4,14 - 8,2,6 10 8 4 6,10,4 8,6,18 10,8,0 10")
    assign(465, "4 6 - 8,4,6 - - 10,8,16 4,10,0 4 - - - - 8 6 - 14 10,6,8 4,10,18 6,4,0 6")
    assign(490, "2 - 2,2,0 - 8,2,14 - 10,8,16 4,10,0 4 - - 8 6 - 10,6,8 4,10,0 4")
    assign(509, "12 6 - 12,12,0 8,12,6 6,2,14 10,8,18 8,6,16 4,10,0 10,8,0 4 - - - 10")
    assign(531, "4 - 6,12,4 8,6,18 10,8,0 10")
    rename(range(348, 541), {14: 12, 11: 10, 15: 14, 10: 11, 13: 24, 24: 13, 12: 15, 4: 5})
    # The second zero feeds the independent equality comparison in f8.
    out[201] += 4 << 11
    # The changed axis lifetimes rotate the scratch FPRs in the
    # visibility checks, projection, and final opacity calculation.
    rename(range(55, 186), f={6: 10, 10: 6})
    rename([192, 195, 224, *range(251, 309)], f={4: 6, 6: 4})
    rename(range(541, 552), f={10: 4, 4: 6, 6: 10})
    return out, order


def guards(raw, relocations):
    def spec(index):
        rows = relocations.get(index * 4, [])
        if not rows:
            return "-"
        (pair,) = rows
        return ":".join(pair)

    words, order = schedule(raw)
    for i, (before, after) in enumerate(zip(struct.unpack(">576I", raw), words, strict=True)):
        old, new = spec(i), spec(order[i])
        if before != after or old != new:
            yield [f"0x{i * 4:X}", f"0x{before:08X}", f"0x{after:08X}", old, new]
