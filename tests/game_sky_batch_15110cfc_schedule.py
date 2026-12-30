"""Derive the sky batcher schedule from IDO output without the ROM or patch table."""
import struct


def origins():
    order = list(range(652))
    order[117], order[119] = 119, 117
    # Reorder independent coordinate stores at the end of each axis case.
    order[183:190] = [186, 183, 185, 184, 187, 189, 188]
    order[201:207] = [203, 201, 202, 204, 206, 205]
    order[212:218] = [214, 215, 213, 217, 216, 212]
    order[220:222] = [221, 220]
    order[244:251] = [249, 250, 245, 246, 248, 244, 247]
    order[254:256] = [255, 254]
    # Convert the two unsigned tile dimensions before computing the quad
    # address and the face offset. Initialize all triangle indices here.
    order[335:400] = [
        340, 337, 348, 343, 345, 346, 347, 349, 350, 351,
        352, 353, 354, 355, 356, 357, 358, 490, 360, 359,
        361, 362, 363, 364, 365, 366, 367, 368, 369, 370,
        371, 372, 374, 375, 378, 379, 377, 335, 336, 381,
        382, 383, 384, 385, 386, 387, 338, 339, 341, 342,
        373, 380, 376, 388, 389, 390, 391, 392, 393, 394,
        395, 396, 397, 398, 399,
    ]
    # Reload px in the branch delay slot, coalescing the redundant
    # fourth-vertex address copy. No store intervenes between reads.
    order[403:412] = [398, 403, 404, 405, 406, 407, 408, 409, 410]
    order[412:459] = range(411, 458)
    for i in (436, 445, 454):
        order[i], order[i+2] = order[i+2], order[i]
    order[459:491] = [
        460, 477, 458, 459, 461, 462, 463, 466, 465, 464, 468, 467,
        469, 470, 471, 472, 473, 474, 475, 476, 482, 478, 479, 480,
        481, 483, 484, 485, 486, 487, 488, 489,
    ]
    assert sorted(order) == sorted([i for i in range(652) if i != 344] + [398])
    return order


def schedule(raw):
    order = origins()
    # The copy is only used to address the fourth vertex. Its base is
    # still live in v1, so that vertex can use v1 like the first three.
    words = struct.unpack('>652I', raw)
    assert words[344] == 0x00602025 and words[398] == 0x8FB80164
    out = []
    for i, j in enumerate(order):
        w = words[j]
        # IDO tests face 2 with xori and a zero branch. Retail uses at.
        if j == 304:
            assert w == 0x39D80002
            w = 0x24010002
        elif j == 305:
            assert w == 0x1700000F
            w = 0x15C10000 | (w & 0xffff)
        op = w >> 26
        if 117 <= i < 335:
            regs = {14: 15, 15: 14, 24: 25, 25: 24, 22: 21, 21: 22, 9: 8}
            # Axis dispatch, followed by separate X, Y and Z coordinate blocks.
            if i < 142:
                regs = {2: 24 if i == 120 or i == 122 else 15, 14: 25, 24: 14}
            if i in (195, 199):
                regs[24] = 15
            if i in (227, 229, 231, 233):
                regs.update({14: 24, 25: 14})
        elif 335 <= i <= 402:
            regs = {7: 6, 6: 4, 21: 22, 8: 7}
            if i <= 340:
                regs.update({15: 24, 24: 25})
            elif i in (379, 380):
                regs[25] = 15
            elif i in (372, 373, 381, 382, 384):
                regs.update({25: 24, 15: 14, 14: 15 if i != 384 else 14})
            elif i >= 385:
                regs.update({14: 15, 15: 24, 25: 14})
        elif 403 <= i < 472:
            regs = {15: 24, 24: 25, 25: 15, 4: 3, 6: 4}
        elif i in range(472, 482):
            regs = {25: 14, 14: 25, 9: 8, 8: 7}
        elif 482 <= i < 491:
            regs = {14: 24, 24: 15, 15: 14}
        elif 491 <= i < 632:
            regs = {14: 24, 24: 14, 22: 21}
        else:
            regs = {}
        shifts = [21, 16]
        if op == 0 and w & 63 == 13:
            shifts = []
        elif op == 0:
            shifts.append(11)
        elif op == 17:
            shifts = [16] if (w >> 21 & 31) in (0, 4) else []
        elif op in (49, 57, 1):
            shifts = [21]
        if op in (2, 3):
            shifts = []
        # Map stack slots for first, count, row, column, axis and both steps.
        if op in (35, 43) and w >> 21 & 31 == 29:
            offset = w & 65535
            slots = {212: 216, 216: 220, 232: 236, 236: 240, 148: 152, 144: 156, 140: 160}
            w += slots.get(offset, offset) - offset
        for shift in shifts:
            reg = w >> shift & 31
            # The face comparison exchanges the following t6 and t8 roles.
            role = {14: 24, 24: 14}.get(reg, reg) if 314 <= j < 632 else reg
            w += (regs.get(role, role) - reg) << shift
        if i in (382, 470, 477, 489):
            # Addition is commutative for these address calculations.
            w = (w & ~0x03ff0000) | ((w & 0x1f0000) << 5) | ((w >> 5) & 0x1f0000)
        if i in (340, 362, 389, 400, 402, 405, 480):
            target = j + 1 + (w & 65535)
            # The second unsigned conversion rejoins at the 0.5 constant.
            join = 374 if i == 362 else target
            w = (w & ~65535) | (order.index(join) - i - 1)
        out.append(w)
    return struct.pack('>652I', *out), order
