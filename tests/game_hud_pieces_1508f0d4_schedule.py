"""Map the compiled HUD update onto the US floating-point register schedule."""
import struct


def schedule(raw):
    w = struct.unpack('>442I', raw)
    order = list(range(len(w)))
    # Rematerialize the array base for piece zero, leaving t3 for the loop.
    # Forward the new scale directly to the comparison instead of reloading.
    order[318:348] = [320, 321, 318, 322, 323, 318, 325, 319, 324, 326, 327, 328,
                      329, 330, 331, 332, 318, 334, 335, 336, 339, 337, 318,
                      341, 342, 343, 346, 347, 344, 345]
    out = [w[i] for i in order]

    def field(i, shift, value):
        out[i] = (out[i] & ~(31 << shift)) | (value << shift)

    def fp(start, end, regs):
        for i in range(start, end):
            word = out[i]
            op = word >> 26
            if op in (49, 57):
                shifts = [16]
            elif op == 17:
                kind = (word >> 21) & 31
                if kind == 8:
                    continue
                shifts = [11]
                if kind >= 16:
                    if word & 63 < 4 or word & 63 >= 48:
                        shifts.append(16)
                    if word & 63 < 48:
                        shifts.append(6)
            else:
                continue
            for shift in shifts:
                reg = (word >> shift) & 31
                field(i, shift, regs.get(reg, reg))

    # Reverse the two equality operands after assigning the load and conversion.
    for start, mapping in ((78, {10: 6, 6: 8, 8: 10}), (118, {6: 18, 18: 4, 4: 8})):
        fp(start, start + 4, mapping)
        field(start + 4, 11, mapping[(w[start] >> 16) & 31])
        field(start + 4, 16, mapping[(w[start + 3] >> 6) & 31])
    fp(142, 150, {8: 6})
    # IDO uses the same two registers in the opposite order for equality.
    field(150, 11, (w[150] >> 16) & 31)
    field(150, 16, (w[150] >> 11) & 31)
    fp(223, 271, {4: 18, 18: 4, 8: 6, 6: 8})
    fp(284, 318, {4: 18, 18: 4, 8: 6, 6: 8})

    # Move the 1.0f high half into taken delay slots and skip its fallthrough copy.
    for i in (214, 234, 252, 267, 279, 289, 315):
        out[i] += 1
        if out[i] >> 26 == 17:
            out[i] |= 2 << 16
        out[i+1] = w[320]
        order[i+1] = 320

    for i in (320, 334, 340):
        field(i, 16, 1)
    for i in (321, 339, 343):
        field(i, 21, 1)
        out[i] = (out[i] & 0xffff0000) | (w[319] & 65535)
        order[i] = 319
    field(323, 16, 11)
    field(325, 21, 11)
    field(325, 16, 11)
    field(327, 21, 10)
    field(327, 16, 11)
    out[328] -= 1
    fp(318, 344, {0: 2, 2: 12, 18: 14, 4: 18, 6: 0, 8: 12})
    field(338, 16, 12)
    fp(344, 366, {0: 2, 2: 12, 12: 14, 10: 4, 18: 8, 6: 0})
    # The four remaining unrolled lanes rotate conversion, sum and reload registers.
    for lane, (conversion, ticks, total, reload_reg) in enumerate(
            ((6, 18, 10, 4), (8, 6, 18, 10), (4, 8, 6, 18), (10, 4, 8, 6))):
        i = 366 + 18 * lane
        field(i + 4, 16, 12 + lane)
        field(i + 5, 16, 12 + lane)
        fp(i, i + 18, {0: 2, 2: 12, 12: 14, 8: conversion, 4: ticks,
                       10: 0, 18: total, 6: reload_reg})
    return struct.pack('>442I', *out), order
