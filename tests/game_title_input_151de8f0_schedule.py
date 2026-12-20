"""Reconstruct the title callback schedule from resolved IDO words.

No ROM or patch ledger is read here. origins maps moved words to the IDO
relocation to retain. The caller compares the full result against retail.
"""
import struct


def schedule(raw):
    w = struct.unpack('>563I', raw)
    out = list(w)
    origins = list(range(len(w)))

    def emit(at, *src):
        for i, j in enumerate(src, at):
            origins[i] = j
            out[i] = w[j]

    def fields(i, rs=None, rt=None, rd=None, op=None, imm=None):
        for val, shift, bits in ((rs,21,5),(rt,16,5),(rd,11,5),(op,26,6),(imm,0,16)):
            if val is not None:
                mask = (1 << bits) - 1
                out[i] = (out[i] & ~(mask << shift)) | ((val & mask) << shift)

    def branch(i, target, **kw):
        fields(i, imm=target-i-1, **kw)

    zero, at, v0, v1, a0, a1, a2, a3, t0, t1, t2 = range(11)
    t6, t7, t8, t9 = 14, 15, 24, 25

    # Invert the exit test to remove the jump around transition setup.
    # Keep the fifth argument on the stack and the flag clear in the delay slot.
    emit(43, 45,44,50,43,46,53,54,55,51,52,56,57,58,59,60)
    branch(43,58,op=4)
    branch(56,559)
    emit(58, 61,62,63,47,49,65,64,66,67,68,69,72,70,71,73,76,77,74,75,
         *range(78,113))
    # Shift count in a1, paired source cursor in v1, first destination in a0.
    fields(60,rt=a1)
    branch(63,91,rs=a1)
    fields(65,rt=a1)
    fields(66,rs=a1)
    branch(67,90)
    fields(68,rs=a1,rt=a1,rd=v1)
    fields(73,rs=a1,rd=a0)
    fields(74,rs=a1)
    fields(75,rt=a1)
    fields(76,rs=a1,rt=a1)
    fields(79,rt=v1)
    fields(80,rs=a1,rt=v1)
    fields(85,rs=v1,rt=v1)
    fields(86,rs=a0,rt=a0)
    fields(87,rs=a0)
    branch(88,78)
    branch(92,96)

    # Execute the first locked-path load only on the taken branch.
    # The unlocked path computes 6*i after reloading the menu pointer.
    emit(112,115,228,117,113,114,120,121,118,119,122,123,116)
    branch(112,229,op=21)
    branch(300,109)

    # Demo entry is exactly one. Keep the comparison constant live for
    # the exit request, instead of storing the byte known to equal it.
    emit(303,303,304,305,306,308,307,*range(310,322))
    fields(303,rt=t7)
    fields(304,rt=t0)
    fields(306,rs=t7,rt=t7)
    branch(307,321,rs=t0,rt=t7)
    fields(308,rt=t8)
    fields(309,rs=t8,rt=t8)
    fields(312,rs=t8)
    branch(313,559)
    fields(314,rt=t6)
    fields(315,rs=t6,rt=t6)
    branch(317,560,rs=t6)
    branch(319,559)
    fields(320,rt=t0)

    # Use the timer's signed LO16 directly in loads/stores. IDO computes
    # a persistent address in a0. Retail keeps the signed value in a0.
    def timer_store(i):
        emit(i,322,336)
        fields(i,rt=at)
        fields(i+1,rs=at,rt=a0,imm=w[323])
        origins[i+1] = 323

    emit(321,322,324,325,326,327,322,328,330,331,332,336,333,335,329,
         337,338,350,342,343,341,344,322,345,336,347,348)
    fields(322,rt=a0,imm=w[323])
    origins[322] = 323
    branch(323,386,rs=a0)
    fields(325,rt=t9)
    fields(326,rt=at)
    fields(328,rs=a0,rt=t9,rd=a0)
    fields(329,rt=a0,rd=t7)
    fields(330,rt=t7,rd=a0)
    fields(331,rs=at,rt=a0,imm=w[323])
    origins[331] = 323
    fields(332,rs=a0)
    branch(333,386)
    fields(335,rs=a0)
    branch(336,347,op=5)
    fields(337,rs=a0,rt=v0)
    fields(338,rs=a0)
    fields(342,rt=at)
    branch(343,371,op=1,rt=1)
    fields(344,rs=at,rt=a0,imm=w[323])
    origins[344] = 323
    branch(345,371)

    # Below 181 and above 60, (timer - 60) fits in a signed halfword.
    # Omit the redundant narrowing and restore the writebacks on the
    # clamped path before applying the 140 hold or 120 confirmation.
    emit(347,353,354,355,326,357)
    fields(347,rt=v0)
    branch(349,352,op=5)
    timer_store(352)
    emit(354,358,359)
    branch(355,363)
    timer_store(356)
    emit(358,360,361,362)
    fields(358,rs=a0)
    branch(359,363)
    fields(360,rt=a0)
    timer_store(361)
    emit(363,364,365,322,366,367,368,369,370)
    fields(363,rt=t6)
    fields(364,rt=a0)
    fields(365,rt=at)
    fields(366,rs=t6,rt=t7)
    fields(367,rs=t7,rt=t9)
    branch(368,372,rs=t9)
    fields(370,rs=at,rt=a0,imm=w[323])
    origins[370] = 323

    # Hoist the shared mode/page constant. Subtract positive 0.5f
    # instead of adding negative 0.5f before the opacity conversion.
    emit(397,416,*range(397,405),413,415,407,408,405,406,411,409,410,414,412)
    fields(397,rt=t0)
    branch(399,560)
    branch(403,560)
    out[410] ^= 1 << 15
    out[415] ^= 1
    emit(442,309)
    fields(455,rt=t0)
    emit(460,462,461,465)
    branch(461,466,op=20,rs=t0,rt=v0)
    fields(529,rt=t0)
    return struct.pack('>563I', *out), origins
