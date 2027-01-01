"""Derive the billboard schedule from the pinned IDO object without a reference image."""

import hashlib, struct


def order():
    m = list(range(1286))
    # Move the step reload before the branch and fill its delay slot.
    m[191:197] = [192, 193, 191, 194, 196, 195]
    m[197:278] = range(198, 279)
    # Fold two allocator argument moves into the size shift.
    m[278] = 280
    m[279:429] = range(282, 432)
    # Keep count*4 in a stack slot for texture addressing as well as count*64.
    m[429:435] = [432, 432, 433, 435, 434, 435]
    m[435:559] = range(436, 560)
    for i, j in [(458, 460), (477, 478), (523, 524), (35, 36), (37, 38)]:
        m[i], m[j] = m[j], m[i]
    # Split the likely delay load between the branch exit and the common join.
    m[559:562] = [561, 560, 568]
    m[566:569] = [279, 567, 566]
    m[738:757] = [739, 740, 743, 738, *range(744, 756), 756, 742, 741]
    m[783:788] = [781, 784, 785, 783, 281]
    m[788:1160] = range(786, 1158)
    for i in (938, 959):
        m[i], m[i + 1] = m[i + 1], m[i]
    # Issue both products using the same signed width. Retain X instead of spilling it.
    m[1160:1208] = [
        1162,
        1158,
        1160,
        1161,
        1159,
        1203,
        1163,
        1167,
        1168,
        1170,
        1171,
        1172,
        1164,
        *range(1173, 1182),
        1165,
        1166,
        1182,
        1183,
        1184,
        1169,
        *range(1185, 1191),
        1193,
        1194,
        1195,
        1197,
        1198,
        1199,
        1201,
        1202,
        1204,
        1205,
        1206,
        1207,
        1192,
        1196,
    ]
    assert len(m) == 1286
    return m


def fields(a):
    op = a >> 26
    if not op:
        return (21, 16, 11)
    if op in (2, 3, 17):
        return ()
    if op in (49, 57):
        return (21,)
    return (21, 16)


def rename(i, r):
    t = {14: 25, 25: 15, 15: 24, 24: 14}
    if 438 <= i <= 439 and r == 15:
        return r
    if i == 460 and r == 25:
        return 15
    if i == 478 and r == 25:
        return 24
    if 463 <= i <= 481 and i != 477 and r == 24:
        return r
    if 476 <= i <= 518 and r in (2, 4):
        return r
    if 521 <= i <= 522 and r == 25:
        return 14
    if i in (521, 522, 524) and r == 24:
        return r
    if 740 <= i <= 753 and r == 14:
        return r
    if 986 <= i <= 1007 and r == 4:
        return r
    if i == 1150 or i == 1271:
        return r
    if 1182 <= i <= 1183 and r == 15:
        return r
    if i == 278:
        return {4: 18, 24: 4}.get(r, r)
    if i < 284:
        return r
    if i < 429:
        return t.get(r, r)
    if i < 435:
        return {429: {25: 3}, 430: {18: 3}, 434: {25: 3}}.get(i, {}).get(r, r)
    if i < 562:
        if i < 446:
            return {24: 3, 25: 24, 15: 25}.get(r, r)
        if i < 519:
            return {2: 4, 4: 2, 25: 14, 14: 15, 15: 25, 24: 14}.get(r, r)
        return t.get(r, r)
    if i < 1143:
        if i == 566:
            return 2 if r == 18 else r
        if 741 <= i <= 756 and r == 3:
            return 2
        if i == 783 and r == 24:
            return 3
        if i == 786:
            return {18: 3, 3: 15}.get(r, r)
        if i == 787:
            return {24: 15, 4: 3}.get(r, r)
        if 920 <= i <= 1012:
            return {**t, 4: 6, 8: 6, 6: 7}.get(r, r)
        if 1017 <= i <= 1053:
            return {**t, 6: 4, 4: 6, 7: 5}.get(r, r)
        if 1089 <= i <= 1096 and r == 20:
            return 18
        return t.get(r, r)
    if i < 1150:
        return {14: 15, 15: 25, 25: 14}.get(r, r)
    if i in (1153, 1164):
        p = 16 if i == 1153 else 11
        return {4: p, p: 4}.get(r, r)
    if i < 1186:
        if i == 1161 and r == 24:
            return 5
        if i == 1165 and r == 24:
            return 17
        if i <= 1162:
            t = {14: 25}
        return {
            **t,
            8: 17,
            7: 10,
            6: 31,
            31: 18,
            9: 5,
            5: 6 if i <= 1162 or i == 1170 else 8,
            4: 9,
        }.get(r, r)
    if i < 1199:
        return {14: 24, 24: 15, 15: 14, 31: 18, 4: 9, 10: 7}.get(r, r)
    if i < 1272:
        return {
            24: 25,
            25: 24,
            5: 8,
            6: 31 if i == 1206 else 4,
            31: 18,
            7: 10,
            4: 9,
            8: 5,
        }.get(r, r)
    return r


def schedule(w):
    m = order()
    labels = {j: i for i, j in enumerate(m)}
    labels[279] = 278
    for i, j in enumerate(m):
        a = w[j]
        op = a >> 26
        for h in fields(a):
            a = (a & ~(31 << h)) | (rename(i, w[j] >> h & 31) << h)
        if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or a >> 21 == 0x228:
            target = j + 1 + ((a + 32768 & 65535) - 32768)
            addr = {560: 576, 567: 575}.get(i, labels[target])
            if i == 567:
                a -= 16 << 26
            a = (a & 0xFFFF0000) | ((addr - i - 1) & 65535)
        if op in (35, 43) and (a >> 21 & 31) == 29:
            slot = a & 65535
            if i == 783:
                slot = 88
            elif i == 434:
                slot = 88
            elif slot in (92, 96, 100, 104):
                slot += 4
            elif slot == 160:
                slot = 144
            a = (a & 0xFFFF0000) | slot
        if i in (429, 430, 786):
            a -= (4 if i == 429 else 2) << 6
        yield a


def schedule_input(raw):
    """Map the bounds and reverse-X comparison profiles back to the original IDO roles."""
    if hashlib.sha256(raw).hexdigest() == "bad01802919d5fa2c0a2f128890a31275a879df95f20fea1566d5f716b61e7ac":
        words = list(struct.unpack(">1286I", raw))
        # Reconstruct the earlier interleaving of the independent RGB and
        # alpha stores. Alpha used v1 before its live range moved past RGB.
        rgb = words[738:753]
        alpha, last, middle, first = (word | (1 << 16) for word in words[753:757])
        words[738:757] = [alpha, *rgb[:2], first, middle, *rgb[2:], last]
        raw = struct.pack(">1286I", *words)
    if hashlib.sha256(raw).hexdigest() == "67f3c2e5c6ef2c7f56f0c4dd6ab6f89c4a0b32ca4551f6152b4c656df4e814f9":
        words = list(struct.unpack(">1286I", raw))
        # The bounds use independent add/subtract operations and three
        # disjoint halfword stores around the first-record initialization.
        words[31], words[32] = words[32], words[31]
        words[36:40] = words[38:40] + words[37:38] + words[36:37]
        # Only these temporary lifetimes rotate. The later t0 saves
        # starting at word 926 reuse 0x64 unchanged.
        slots = {0x60: 0x68, 0x64: 0x60, 0x68: 0x64}
        for i in (94, 95, 282, 293, 411, 458, 486, 494, 503, 506, 520, 761, 764, 771, 781):
            word = words[i]
            if word >> 26 not in (35, 43) or (word >> 21) & 31 != 29:
                raise ValueError("expected billboard stack access")
            words[i] = (word & 0xFFFF0000) | slots[word & 0xFFFF]
        raw = struct.pack(">1286I", *words)
    if hashlib.sha256(raw).hexdigest() != "82b4c085540db64be846fe31ff6bcb7299af112fb41184f5ea3eb89eab7b86b2":
        return raw
    words = list(struct.unpack(">1286I", raw))
    # step + 1 != 0 and step != -1 have the same branch target.
    words[216] = 0x2401FFFF  # li at, -1
    words[218] = 0x1501000D  # bne t0, at, +13
    # After the comparison, IDO rotates t6, t7, t8 and t9.
    roles = {14: 24, 15: 25, 24: 15, 25: 14}
    for i in range(223, len(words)):
        for shift in fields(words[i]):
            reg = (words[i] >> shift) & 31
            if reg in roles:
                words[i] ^= (reg ^ roles[reg]) << shift
    return struct.pack(">1286I", *words)


def frame_schedule(raw, refs):
    """Recover the prior channel setup and phase-loop order with its bindings."""
    if hashlib.sha256(raw).hexdigest() != "b535de696d8e3a1200a1223b9cd591c005d117345949faa535839536d4183937":
        return raw, refs
    # Map each previous position to the matching instruction in the new build.
    source = list(range(1286))
    source[520:541] = [
        529, 520, 522, 523, 524, 530, 531, 532, 525, 533, 534,
        528, 535, 521, 536, 538, 539, 526, 527, 540, 537,
    ]
    # The index shift now runs only on the phase-update path. The intervening
    # callback block moves one word earlier, including its three call sites.
    source[918:924] = [1018, 919, 918, 920, 922, 921]
    source[924:1016] = range(923, 1015)
    source[1016:1027] = [1019, 1020, 1021, 1015, 1016, 1017, 1024, 1025, 1026, 1022, 1023]
    assert sorted(source) == list(range(1286))
    current = struct.unpack(">1286I", raw)
    previous = [current[j] for j in source]
    previous[917] += 1
    previous[1013] -= 1
    bindings = {4 * i: refs[4 * j] for i, j in enumerate(source) if 4 * j in refs}
    return struct.pack(">1286I", *previous), bindings


def rows(raw, refs):
    previous, bindings = frame_schedule(raw, refs)
    canonical = schedule_input(previous)
    if (
        hashlib.sha256(canonical).hexdigest()
        != "83df1876f05a1bd2ba89ee824b5ddbc7553d238f8298329de07e9e581693e2a7"
        or hashlib.sha256(repr(sorted(bindings.items())).encode()).hexdigest()
        != "450f823fec563fb8d92936bf5fe454d0d3c15ef1215b12e2e344a31d4da61e63"
    ):
        raise ValueError("billboard IDO payload or relocation drift")

    def rel(i, table=refs):
        r = table.get(i * 4, [])
        assert len(r) <= 1
        return ":".join(r[0]) if r else "-"

    w = struct.unpack(">1286I", raw)
    for i, (j, b) in enumerate(zip(order(), schedule(struct.unpack(">1286I", canonical)))):
        if w[i] == b and rel(i) == rel(j, bindings):
            continue
        reason = (
            "Restore billboard register allocation and spill slots"
            if i == j
            else "Restore billboard instruction order and register allocation"
        )
        yield f"generated_1A89B0,func_1517BBAC,0x{i*4:03X},0x{w[i]:08X},0x{b:08X},{rel(i)},{rel(j, bindings)},{reason},,,false"


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments.game_paired_ground_constructor_match import payload

    raw, refs = payload(Path(sys.argv[1]), "func_1517BBAC")
    print("\n".join(rows(raw, refs)))
