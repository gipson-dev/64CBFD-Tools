"""Derive orientation scheduling from a pinned IDO object without reading a reference image."""

import hashlib, struct


def order():
    m = list(range(1293))
    m[50:57] = [53, 56, 50, 52, 51, 54, 55]
    m[344:350] = [349, *range(344, 349)]
    # Forward the sentinel to both angle stores without the reload at 442.
    m[432:444] = [433, 440, 434, 435, 436, 432, 437, 438, 439, 444, 443, 441]
    m[444:687] = range(445, 688)
    m[642:656] = [650, 643, 644, 645, 646, 647, 649, 651, 655, 648, 652, 653, 654, 656]
    # The gate reloads a1 and t0 and stores them back unchanged in IDO.
    m[687:695] = [690, 691, 692, 696, 697, 695, 699, 698]
    m[695:1140] = range(700, 1145)
    # Advance the column cursor in the likely slot, and the input in the loop delay slot.
    m[1106:1116] = [1120, 1113, 1114, 1115, 1116, 1118, 1117, 1112, 1111, 1119]
    # Duplicate the relative-mode load into the interpolation exit delay slot.
    m[1140:1143] = [1146, 1145, 1153]
    m[1143:] = range(1147, 1297)
    for i, j in [(251, 253), (710, 711), (870, 871), (874, 875)]:
        m[i], m[j] = m[j], m[i]
    return m


def regs(a):
    op = a >> 26
    if op == 0:
        return [21, 16, 11]
    if op in (2, 3):
        return []
    if op == 17:
        r = a >> 21 & 31
        if r == 8:
            return []
        if r < 8:
            return [16, 11] if r in (0, 4) else [16]
        return [16, 11, 6] if a & 63 < 4 else [16, 11] if a & 63 >= 48 else [11, 6]
    return [21, 16]


def mask(a):
    return sum(31 << h for h in regs(a))


def fp(a, h):
    op = a >> 26
    if op in [49, 57]:
        return h == 16
    if op != 17:
        return False
    return h != 16 or a >> 21 & 31 >= 16


def reg(i, r, isfp):
    if not isfp:
        if 235 <= i <= 245 and i != 237:
            return {25: 14, 14: 25, 15: 24, 24: 15}.get(r, r)
        if i == 1114 and r == 4:
            return 3
        return r
    A = {4: 10, 10: 4, 6: 8, 8: 6}
    B = {4: 6, 6: 4, 8: 10, 10: 8}
    C = {4: 8, 8: 4, 6: 10, 10: 6}
    T = {0: 12, 2: 0, 12: 2}
    if i < 221:
        return {0: 6, 4: 8, 8: 4}.get(r, r)
    if i in (251, 253):
        return r
    if i == 415:
        return 4
    if 353 <= i < 432:
        return A.get(r, r)
    if i < 432:
        return {**A, **T}.get(r, r)
    if i in (433, 441, 443):
        return 14 if r != 18 else r
    if i == 436 or i == 438:
        return 10
    if i < 564:
        if 459 <= i <= 467:
            return {4: 6, 8: 4, 10: 6}.get(r, r)
        return {**B, **T}.get(r, r)
    if i < 637:
        return {**T, 4: 10, 6: 14 if i < 582 else 8, 8: 4, 10: 6}.get(r, r)
    if i < 662:
        if i in (653, 654) and r == 4:
            return 6
        if i in (642, 649) and r == 6:
            return 8
        return {0: 14, 4: 8, 8: 4}.get(r, r)
    if i < 709:
        return {**C, 16: 12}.get(r, r)
    if i < 755:
        return {**C, 2: 16, 14: 12, 16: 14}.get(r, r)
    if i < 809:
        return {**C, 2: 16, 12: 2, 16: 12}.get(r, r)
    if i == 809:
        return {**C, 16: 12}.get(r, r)
    if i == 811:
        return {**C, 12: 16}.get(r, r)
    if i < 870:
        return {**C, 12: 16, 14: 12, 16: 14}.get(r, r)
    if i < 874:
        return {4: 8}.get(r, r)
    if i < 882:
        return {6: 4, 8: 10, 10: 6}.get(r, r)
    return C.get(r, r)


def schedule(w):
    m = order()
    labels = {j: i for i, j in enumerate(m)}
    for i, j in enumerate(m):
        a = w[j]
        op = a >> 26
        if i in (648, 654, 658, 872, 876):
            a = (a & ~0x1FF800) | ((a >> 11 & 31) << 16) | ((a >> 16 & 31) << 11)
        for h in regs(a):
            a = (a & ~(31 << h)) | (reg(i, a >> h & 31, fp(a, h)) << h)
        if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or a >> 21 == 0x228:
            p = j + 1 + ((a + 32768 & 65535) - 32768)
            addr = {854: 870, 1105: 1115, 1112: 1107, 1141: 1150}.get(i, labels[p])
            a = (a & 0xFFFF0000) | ((addr - i - 1) & 65535)
        if op in (35, 43, 49, 57) and a >> 21 & 31 == 29:
            k = a & 65535
            if k in (208, 216):
                a -= 8
            if k in (108, 220, 224, 228, 232, 252, 256, 260):
                a -= 4
            if k in (244, 248):
                a -= 12
        if i == 1107:
            a += 16
        yield a


def rows(raw, refs):
    if (
        hashlib.sha256(raw).hexdigest()
        != "27a3108c211a96d139e0398222934d65208ef812c0530b301b325df19122863d"
        or hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        != "fa5d23cad8d918b17845b38915712f0014b529c6d06b5edc3d815555ddec0daf"
    ):
        raise ValueError("orientation IDO payload or relocation drift")

    def rel(i):
        r = refs.get(i * 4, [])
        assert len(r) <= 1
        return ":".join(r[0]) if r else "-"

    w = struct.unpack(">1297I", raw)
    output = iter(zip(order(), schedule(w)))
    for i, a in enumerate(w):
        omit = i in (442, 688, 689, 693)
        if omit:
            j, b = i, a
            reason = "Omit redundant orientation spill or reload"
        else:
            j, b = next(output)
            if a == b and rel(i) == rel(j):
                continue
            reason = (
                "Restore orientation registers and spill slots"
                if i == j
                else "Restore orientation instruction order and register allocation"
            )
        yield f"generated_64120,func_15038620,0x{i*4:03X},0x{a:08X},0x{b:08X},{rel(i)},{rel(j)},{reason},,,{str(omit).lower()}"
    assert next(output, None) is None


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments.game_paired_ground_constructor_match import payload

    raw, refs = payload(Path(sys.argv[1]), "func_15038620")
    print("\n".join(rows(raw, refs)))
