"""Model the register allocation and stack layout of the actor dimension helper.

Input is the bound IDO scale-reuse draft. No retail bytes or ledger are read.
All table and global relocations remain at the same instruction indices.
"""
import struct


def schedule(raw):
    words = struct.unpack('>317I', raw)
    out = list(words)
    sp, ra = 29, 31

    def memory(op, reg, offset):
        return op << 26 | sp << 21 | reg << 16 | offset

    def rename(word, shift, mapping):
        reg = word >> shift & 31
        return word ^ ((reg ^ mapping.get(reg, reg)) << shift)

    # The fourth argument is already homed. Home both other destinations
    # directly and use the freed local slots to preserve ra and the f20 pair.
    out[1:11] = [memory(43, ra, 28), memory(61, 20, 16), words[3],
                 memory(43, 6, 168), words[1], words[5], words[7], words[10],
                 words[8], words[9]]
    # State 4 converts the radius before loading the second multiplier.
    out[39:42] = words[40], words[41], words[39]
    # Publish height before scaling radius. Branch to the common output path
    # with the base-radius write in the delay slot.
    out[285] = words[287]
    out[287] = 4 << 26 | 1

    # v0 holds the state/subtype scratch, v1 the state pointer, t0 the
    # scale flag. Fold the dims address into sp before reusing t0.
    gp = {2: 8, 3: 2, 5: 3}
    for i in range(7, 289):
        word = out[i]
        op = word >> 26
        fp = {0: 18, 2: 20, 12: 0, 14: 2}  # height, radius and shared constants
        if i <= 69:
            fp.update({18: 4})
            if 39 <= i <= 43:
                fp.update({4: 6, 6: 8})
            if 52 <= i <= 55:
                fp[8] = 18
        elif i <= 157:
            fp.update({4: 6, 6: 8})
        elif i <= 165:
            fp.update({8: 10, 10: 4, 18: 6})
        elif i <= 180:
            fp.update({4: 8, 6: 10})
        elif i <= 240:
            fp.update({8: 6, 18: 4, 10: 8})
        elif i <= 249:
            fp[4] = 10
        elif i <= 278:
            fp.update({18: 8, 4: 6, 6: 4})
            if i <= 272:
                fp[8] = 4
        else:
            fp.update({14: 10, 16: 6, 10: 4})

        if op in (49, 57):  # lwc1, swc1
            if word >> 21 & 31 == 8:
                word = memory(op, word >> 16 & 31, (word & 65535) + 56)
            else:
                word = rename(word, 21, gp)
            word = rename(word, 16, fp)
        elif op == 17:
            fmt = word >> 21 & 31
            if fmt != 8:  # leave the FP branch untouched
                word = rename(word, 11, fp)
                if fmt in (16, 20):
                    if word & 63 in (0, 2, 60):
                        word = rename(word, 16, fp)
                    if word & 63 != 60:
                        word = rename(word, 6, fp)
        else:
            word = rename(word, 21, gp)
            if op == 0:
                word = rename(word, 11, gp)
            if op != 1:
                word = rename(word, 16, gp)
        out[i] = word

    # Fuse each duplicated volatile destination load into its NULL test.
    # A taken likely branch preloads the next pointer or return address.
    for start, src, offset, ptr, value, source_fp, result_fp in (
            (289, 295, 164, 10, 12, 8, 10),
            (297, 304, 168, 13, 15, 6, 4),
            (305, 311, 172, 24, 9, 20, 8)):
        last = start == 305
        out[start] = memory(35, ptr, offset)
        out[start + 1] = 20 << 26 | ptr << 21 | (6 if last else 7)
        out[start + 2] = memory(35, ra, 28) if last else memory(35, 13 if ptr == 10 else 24, offset + 4)
        if not last:
            out[start + 3] = memory(49, source_fp, 156 if start == 289 else 152)
        pos = start + (3 if last else 4)
        out[pos] = (words[src] & ~0xFFC0) | source_fp << 11 | result_fp << 6
        out[pos + 1] = (words[src + 1] & ~0x1FF800) | value << 16 | result_fp << 11
        out[pos + 2] = words[src + 2]
        out[pos + 3] = (words[src + 3] & 0xFC00FFFF) | ptr << 21 | value << 16
    out[312:] = memory(35, ra, 28), memory(53, 20, 16), words[316], words[315], words[310]
    return struct.pack('>317I', *out)
