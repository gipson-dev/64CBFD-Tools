"""Map raw IDO text queue instructions to the retail schedule, without ROM input."""
import struct


def schedule(raw, *, queue_first=False, saved_first=False):
    w = struct.unpack('>415I', raw)
    out = list(w)
    origins = list(range(len(w)))

    def rename(start, end, mapping):
        for i in range(start, end):
            op = out[i] >> 26
            if op == 3:  # jal has no register fields
                continue
            shifts = (21, 16, 11) if op == 0 else (21,) if op == 57 else (21, 16)
            for shift in shifts:
                reg = out[i] >> shift & 31
                out[i] ^= (reg ^ mapping.get(reg, reg)) << shift

    # Replace the shared tick address with separate load and store pairs.
    # The store in the branch delay slot also runs on the empty queue path.
    if saved_first:
        # The tick address pair now follows the saved-register prologue.
        origins[13:21] = [13, 14, 16, 17, 13, 18, 20, 14]
    elif queue_first:
        # IDO loads the queue head at word 17. Words 21 through 27
        # already match, including both display-list command stores.
        origins[2:21] = [*range(4, 15), 2, 3, 16, 17, 2, 18, 20, 3]
    else:
        origins[2:28] = [*range(4, 15), 2, 3, 16, 20, 2, 18, 23, 3, 22, 17, 21, 24, 26, 27, 25]
    for i in range(2, 28):
        out[i] = w[origins[i]]
    at, v0, v1, a0, a1 = range(1, 6)
    t0, t1, t2, t3, t4, t5, t6, t7 = range(8, 16)
    s3, s4, t8, t9 = 19, 20, 24, 25
    low = w[origins[14]] & 65535
    rename(13, 14, {a1: t6})
    out[14] = 35 << 26 | t6 << 21 | t6 << 16 | low
    rename(17, 18, {a1: at})
    out[19] = w[origins[19]] + (origins[19] - 19)
    out[20] = 43 << 26 | at << 21 | t7 << 16 | low

    # The saved image pointer and text shadow flag trade registers. The
    # two icon resources each have a shorter lifetime than the text flag.
    for i in (38, 39, 51, 84, 152, 236, 237, 239):
        rename(i, i + 1, {s3: s4, s4: s3})
    temps = {t0: t2, t1: t3, t2: t4, t3: t6, t4: t1, t5: t8, t6: t5,
             t7: t0, t8: t9, t9: t7, s4: s3}
    if w[275] == 0x29890040:
        # The explicit pulse test puts the later temporaries in retail order.
        rename(257, 272, {**temps, s3: t7})
        rename(273, 279, {t2: t4, t4: t1, t1: at})
        temps = {s4: s3}
    else:
        rename(257, 309, {**temps, s3: t7})
    rename(309, 314, {**temps, s3: a0})
    rename(314, 319, {**temps, v1: v0})
    rename(319, 356, {**temps, s3: a0})
    rename(382, 384, temps)
    return struct.pack('>415I', *out), origins
