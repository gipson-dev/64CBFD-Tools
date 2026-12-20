"""Reorder the IDO actor pass without consuming the ROM or patch ledger."""
import struct


def schedule(raw):
    w = struct.unpack('>425I', raw)
    # Replace the spill/reload of the six-byte input buffer address with
    # a second stack-relative add. The call delay slot supplies its size.
    order = [*range(121), *range(122, 141), 121, 120, *range(143, 212),
             218, *range(212, 218), 219, *range(221, 234), 218, 235,
             236, 237, 234, *range(238, 425)]
    out = [w[i] for i in order]

    def rename(start, stop, mapping):
        for i in range(start, stop):
            op = out[i] >> 26
            if op in (2, 3, 49, 53, 57, 61):
                continue
            if op == 17:
                if (out[i] >> 21) & 31 not in (0, 4):
                    continue
                shifts = (16,)
            else:
                shifts = (21, 16, 11) if op == 0 else (21, 16)
            for shift in shifts:
                reg = (out[i] >> shift) & 31
                out[i] ^= (reg ^ mapping.get(reg, reg)) << shift

    def immediate(i, value):
        out[i] = (out[i] & 0xffff0000) | (value & 0xffff)

    v0, v1, a0, t2, t3, t6, t7, t8, t9 = 2, 3, 4, 10, 11, 14, 15, 24, 25
    immediate(0, -112)
    immediate(423, 112)
    rename(33, 42, {v1: v0})
    for i in (52, 77, 84, 90, 107):
        immediate(i, 338 - i - 1)
    immediate(114, 145 - 115)
    for i in (120, 141):
        immediate(i, 92)
    rename(141, 142, {a0: t8})
    rename(143, 144, {t9: t8})

    # The address rematerialization releases a temporary at the camera test.
    rotate = {t6: t9, t7: t6, t8: t7, t9: t8}
    rename(162, 211, rotate)
    rename(211, 212, {v0: t8})
    rename(212, 213, {t6: t9})
    rename(226, 231, rotate)
    # Fold the low half of the class address into each byte access.
    rename(229, 230, {v0: t8})
    rename(232, 234, {v0: 1})
    for i in (229, 233):
        immediate(i, w[220])
        order[i] = 220
    immediate(231, 234 - 232)
    rename(234, 236, {t6: t9})
    temps = {t6: t8, t7: t6, t8: t7}
    rename(238, 338, temps)
    immediate(340, 47 - 341)
    rename(349, 372, {t2: t3, t3: t2})
    rename(356, 370, temps)
    # The record base and the product are the two operands of addu.
    rename(371, 373, {t6: t9, t9: t8})
    rename(373, 374, {t6: t8})
    rename(374, 409, temps)
    return struct.pack('>424I', *out), order
