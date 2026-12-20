"""Derive the tiled sprite schedule from the bound IDO body without ROM input."""
import hashlib
import struct

from tools.tests.test_game_tiled_sprite_1509629c_owner import DIVISION_SHA256


def schedule(raw):
    if hashlib.sha256(raw).hexdigest() != DIVISION_SHA256:
        raise ValueError("Unexpected tiled sprite compiler output")
    w = struct.unpack('>421I', raw)
    v0, v1, a0, a1, a2, a3, t0, t1, t2, t3, t4, t5 = range(2, 14)
    t6, t7, t8, t9, s0, s1 = 14, 15, 24, 25, 16, 17

    # Source indices by basic block. Keep the texture in s0 through tile
    # setup, spill it only at the loop, and use s1 for the incoming flags.
    order = [
        0, 1, 3, 14, 15, 2, 4, 5, 6, 5, *range(7, 14), *range(16, 21),
        25, 26, 23, 28, 29, 30, 31, 32, 24, 34, 33, 30, *range(35, 47),
        27, *range(47, 56), 76, *range(57, 76),
        # Compute the column quotient before the row quotient.
        79, 80, 81, 56, 82, 83, 77, 78, 85, 86, 84, 87, 88, 89,
        91, 92, 104, 90, *range(93, 104), 107, 105, 129, 121, 109,
        *range(110, 121),
        # Store the tile base before adding the frame displacement.
        132, 155, *range(123, 127), 130, 132, 131, 127, 128, 134, 135,
        139, 142, 136, 122, 137, 138, 133, 141, 152, 153,
        # Annul the return-value move when columns are positive.
        140, 402, 154, 143, 144, 156, 146, 147, 148, 145, 146, 157,
        149, 150, 21, 151, 158, 159, *range(160, 181),
        204, 181, 183, 182, *range(184, 204), 205, 206, 207, 210, 209,
        *range(212, 397), 398, 399, 397, 109, *range(400, 421),
    ]
    out = [w[i] for i in order]

    def edit(i, rs=None, rt=None, rd=None, fd=None, imm=None, op=None):
        for shift, value, mask in ((26, op, 63), (21, rs, 31), (16, rt, 31),
                                   (11, rd, 31), (6, fd, 31), (0, imm, 65535)):
            if value is not None:
                out[i] = (out[i] & ~(mask << shift)) | ((value & mask) << shift)

    def branch(i, target, **fields):
        edit(i, imm=target - i - 1, **fields)

    edit(7, rs=a1, rd=s0)
    edit(8, rt=s1)
    edit(22, rs=s0)
    edit(23, rs=s0, rt=a2)
    edit(24, rs=s1)
    edit(25, rd=a3)
    edit(27, rs=a2, rd=v1)
    edit(28, rs=a3, rt=a3)
    edit(29, rs=v1, rt=v1)
    edit(30, rs=s1, rt=t6)
    edit(31, rt=a3)
    branch(32, 46, rs=t6)
    edit(36, rt=t9)
    edit(37, rt=t9, rd=t6)
    edit(39, rt=t6)
    edit(41, rt=t5)
    edit(43, rs=t5, rt=t8)
    branch(44, 54)
    edit(45, rs=t8, rd=t5)
    for i in (48, 49):
        edit(i, rt=t8)
    edit(52, rt=t5)
    edit(54, rs=s1, rt=t9)
    edit(55, rs=t9)
    edit(56, rt=t1)
    edit(59, rs=a2)
    edit(60, rd=t8)
    edit(62, rs=t8)
    edit(66, rt=t7)
    edit(68, rs=t7)

    # Width in a3, height in v1. Keep the row count in t3 across columns.
    edit(76, rs=t1, rt=a3, rd=t6)
    edit(77, rs=t6, rt=t7)
    edit(78, rs=t7, rt=a3)
    edit(79, rt=a2)
    edit(80, rd=a1)
    edit(81, rt=t1)
    edit(82, rs=a2, rt=v1, rd=t8)
    edit(83, rs=t8, rt=t9)
    edit(84, rs=t9, rt=v1)
    edit(86, rt=a2)
    edit(89, rd=v0)
    for i in (94, 98):
        edit(i, rs=a3)
    edit(100, rs=t7)
    edit(105, rt=a1)
    edit(107, rs=s0, rt=t7)
    edit(108, rs=v0, rd=t3)
    edit(109, rs=a1, rd=a0)
    for i in (110, 114):
        edit(i, rs=v1)
    edit(116, rs=t9)
    edit(121, rt=t7)
    edit(123, rt=v0)
    edit(127, rs=t7, rd=t8)
    edit(128, rt=t8)
    edit(129, rt=t8)
    edit(132, rs=s0)
    edit(134, rs=v0, rt=t9)
    edit(135, rs=t9, rt=v1)
    edit(136, rs=s0, rt=t7)
    edit(137, rd=v0)
    edit(138, rt=t7)
    edit(139, rs=s0, rt=t6)
    edit(140, rt=t8)
    edit(141, rt=t6)
    edit(142, rd=t7)
    edit(143, rs=a2, rt=t7, rd=t0)
    branch(144, 404, op=0x16, rs=a1)  # blezl
    edit(146, rt=t0)
    edit(151, rd=30)
    edit(153, rd=26)
    edit(157, rt=a3)
    edit(158, rt=s0)
    edit(161, imm=172)

    # v0 holds the prior column, a1 the incremented index. The last-column
    # path can use a0 instead of a1 because equality dominates that path.
    edit(162, rs=v0, rt=a1)
    edit(163, rt=24, imm=172)
    edit(164, rt=t0)
    edit(166, rs=a0, rt=a1)
    edit(168, rt=t8)
    edit(169, rs=a0, rt=t6)
    edit(170, rs=t6, rt=t8)
    edit(171, rd=t9)
    edit(172, rs=t1, rt=t9)
    edit(173, rt=v1)
    edit(176, rt=v1)
    edit(177, rs=v1, rt=t7)
    edit(178, rt=t7)
    edit(179, rt=t6)
    edit(181, rt=v0)
    edit(182, rt=t6)
    edit(184, rs=t0, rt=t7)
    edit(186, rs=v0)
    edit(188, rt=26)
    edit(189, rd=2, rt=16)  # commute x + scaled width
    edit(193, rt=t9)
    edit(194, rd=26)
    edit(195, rt=t9)
    edit(199, rt=14)
    edit(202, rd=30)
    edit(206, rs=v0)
    edit(209, rt=t7)
    edit(210, rs=t3)
    edit(211, rt=t5)
    edit(217, rt=t0, imm=328)
    edit(228, rt=a0, imm=280)
    edit(233, rt=24)
    edit(239, rd=26)
    edit(246, rt=14)
    edit(249, rd=30)
    for i in (257, 280):
        edit(i, imm=324)
    for i in (268, 277):
        edit(i, imm=276)
    for i in (271, 279):
        edit(i, imm=288)
    edit(273, imm=w[146] & 65535)  # reload 32.0f in f14 after the call
    edit(325, rt=t5)
    edit(392, fd=24, rt=26)
    edit(394, rt=t3)
    edit(396, rt=t1)
    edit(397, rt=t0, imm=328)
    edit(398, rt=a1, imm=176)
    edit(399, rt=a0)
    edit(400, rs=a1, rd=v0)
    branch(401, 162, rs=a1, rt=a0)
    return struct.pack('>422I', *out)
