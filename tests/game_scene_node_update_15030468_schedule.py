"""Derive the retail node update schedule from the scale and spin draft.

No ROM or patch ledger inputs. Return the IDO origin of every relocated word.
"""
import struct


def schedule(raw):
    w = struct.unpack('>416I', raw)
    origins = list(range(27)) + list(range(26, 91)) + list(range(92, 269))
    origins += [17] + list(range(269, 333)) + [91] + list(range(333, 343))
    origins += list(range(344, 397)) + [398, 397, 399, 400, None, None] + list(range(401, 416))
    assert len(origins) == 419
    out = [w[j] if j is not None else 0 for j in origins]

    def emit(at, *seq):
        for i, j in enumerate(seq, at):
            origins[i] = j
            out[i] = w[j]

    def fields(i, rs=None, rt=None, rd=None, op=None, imm=None):
        for val, shift, mask in ((rs, 21, 31), (rt, 16, 31), (rd, 11, 31),
                                 (op, 26, 63), (imm, 0, 65535)):
            if val is not None:
                out[i] = (out[i] & ~(mask << shift)) | ((val & mask) << shift)

    def branch(i, target, **kw):
        fields(i, imm=target - i - 1, **kw)

    def move(i, dst, src):
        out[i] = (src << 21) | (dst << 11) | 0x25

    zero, at, v0, v1, a0, a1, a2, a3, t0, t1, t2, t3, t4, t5, t6, t7 = range(16)
    s0, s1, s2, s3, s4, s5, s6, s7, t8, t9 = range(16, 26)
    sp, s8 = 29, 30

    # Keep the two matrix pointers live in s4/s5 across the outer pass loop.
    emit(17, 18, 19, 20, 21, 23, 24, 17, 343, 343, 25)
    fields(19, imm=416)
    fields(20, imm=420)
    fields(21, rt=s8)
    fields(22, rt=s7)
    fields(23, rt=s6)
    fields(24, rt=s5)
    fields(25, rt=s4, imm=496)
    fields(27, rt=t6, imm=420)
    fields(29, rt=t7, imm=416)
    fields(30, rs=t6)
    branch(32, 405, rs=t7)
    branch(35, 398)
    for i in (36, 37, 396, 397):
        fields(i, rt=t8, imm=420)
    fields(40, rs=t8)
    fields(42, rt=t9)
    fields(43, rt=t3)
    fields(44, rs=t9)
    fields(46, rt=t3, imm=416)
    for i in (47, 55, 66, 83, 105, 116):
        branch(i, 395)
    fields(52, rt=t4)
    fields(53, rs=t4)
    fields(59, rt=t5)
    fields(60, rd=s3)
    fields(62, rt=t5)
    fields(71, rd=t6)
    fields(72, rt=t6)
    for i in (75, 87, 91, 99, 108):
        fields(i, rs=s3)

    # Let the shared attachment test handle the no-matrix case.
    fields(85, rt=v1)
    fields(86, rs=v1)
    fields(88, rt=v0)
    branch(89, 337, op=4, rs=v0)
    out[90] = 0
    branch(92, 335)
    move(93, s4, zero)
    fields(94, rt=v0)
    branch(96, 137, rs=v0)
    fields(97, rs=v0)
    fields(109, imm=408)
    fields(111, imm=404)

    # Convert a parent joint in the stack buffer. The ordinary branch uses
    # the selected actor joint directly. Reuse its address for both paths.
    emit(118, 118, 119, 119, 121, 122, 123, 120, 124, 126, 127, 129, 128, 125,
         *range(130, 142))
    fields(118, rt=t8)
    fields(119, rt=t7, imm=424)
    move(120, s4, t7)
    branch(121, 133, rs=t8)
    fields(122, imm=424)
    fields(123, rt=t4)
    fields(124, rt=t3, imm=408)
    move(125, a0, t7)
    fields(126, rt=t4, rd=t5)
    fields(127, rs=t3, rt=t5)
    fields(128, imm=408)
    move(130, s5, t7)
    fields(134, imm=408)
    fields(136, rt=v1)
    fields(139, rs=a0, rt=t8, rd=s4)
    branch(140, 332, rs=v1)
    fields(141, rt=t4)
    fields(142, rs=t4, rt=t4)

    # Index the output buffer in the transform test's delay slot.
    emit(143, 147, 149, 144, 150, 145, 142, 143, 148, 151, 152)
    fields(143, rt=t5)
    fields(144, rs=s4)
    fields(145, rt=t4, rd=t3)
    branch(146, 224, rs=t5)
    fields(147, rs=v1, rt=t3, rd=s5)
    for i in (151, 152, 226, 230, 232, 304, 305, 306, 307, 309, 322):
        fields(i, rs=s4)
    fields(189, rt=s6)
    for i, tmp in ((202, t7), (208, t9), (211, t8)):
        fields(i, rt=tmp)
        fields(205 if i == 202 else i + 1, rs=tmp)
    for i in (221, 297, 301, 327, 331):
        move(i, a1, s5)
    branch(222, 332)
    fields(224, rt=t4)
    branch(227, 304, rs=t4)
    fields(244, rt=s8)
    fields(269, rt=t5)
    branch(275, 233, rt=t5)
    for i in (286, 291, 294, 295, 316, 321, 324, 325):
        fields(i, imm=(out[i] & 65535) - 8)

    # Publish the selected matrix and later check three allowed states.
    branch(332, 337)
    move(334, s4, zero)
    move(335, s5, zero)
    branch(337, 356)
    fields(338, rt=t6)
    fields(340, rt=t7)
    fields(341, rt=t4)
    branch(342, 349)
    fields(344, rs=t7, rt=t7)
    fields(345, rt=t7, rd=t9)
    fields(346, rt=t9, rd=t8)
    fields(348, rs=t8, rt=s5)
    fields(349, rs=t4, rt=t4)
    fields(350, rt=t4, rd=t3)
    fields(351, rt=t3, rd=t5)
    fields(352, rs=t5, rt=s4)
    fields(355, rt=t6)
    fields(356, rt=a1)
    fields(358, rs=t6)
    fields(364, rs=s3, rt=t7)
    fields(365, rs=t7)
    fields(368, rd=a1)
    fields(369, rt=s7)
    fields(371, rs=a1)
    fields(387, rd=t9)
    fields(389, rt=t9)

    # A signed pass limit replaces the equality test. Spill the cached
    # matrix pointers only at the ordinary loop exit.
    branch(395, 38)
    fields(398, rs=t8, rt=t4)
    fields(399, op=10, rs=t4, rt=at)
    branch(400, 27, rs=at, rt=zero)
    fields(401, rt=t4, imm=420)
    fields(402, op=43, rs=sp, rt=s5, imm=492)
    fields(403, op=43, rs=sp, rt=s4, imm=496)
    return struct.pack('>419I', *out), origins
