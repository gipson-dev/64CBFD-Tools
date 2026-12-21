"""Derive the chain-update guards from the IDO object, without a reference image.

Register choices describe definitions by word index. All consumers follow
their reaching definitions, including loads used in branch delay slots.
The loop additionally trades spill traffic for repeated component reads.
Use the companion symbolic and execution checks to audit that trade.
"""

import struct, hashlib, json
from itertools import product

name = "func_1503B9BC"


def operands(x):
    op = x >> 26
    r = x >> 21 & 31
    t = x >> 16 & 31
    d = x >> 11 & 31
    f = x & 63
    if op == 0:
        if f == 8:
            return [r], []
        if f == 16:
            return [65], [d]
        if f == 27:
            return [r, t], [65]
        return ([t] if not f else [r, t]), [d]
    if op in (1, 23):
        return [r], []
    if op == 3:
        return [], [31]
    if op in (4, 5, 20, 21, 40, 41, 43):
        return [r, t], []
    if op in (9, 10, 12, 33, 35, 36, 37):
        return [r], [t]
    if op == 15:
        return [], [t]
    if op in (49, 53):
        return [r], [32 + t]
    if op in (57, 61):
        return [r, 32 + t], []
    if op == 17:
        if r == 4:
            return [t], [32 + d]
        if r == 8:
            return [64], []
        return [32 + d] + ([32 + t] if f < 4 or f >= 48 else []), [
            64 if f >= 48 else 32 + (x >> 6 & 31)
        ]
    raise ValueError(hex(x))


def flow(words):
    # Distinguish direct entries from execution as a branch delay slot.
    incoming = {(0, None): {r: {-r - 1} for r in range(66)}}
    reads = {}
    todo = [(0, None)]
    while todo:
        key = todo.pop()
        i, pending = key
        x = words[i]
        op = x >> 26
        state = incoming[key].copy()
        src, dst = operands(x)
        values = [state[r] for r in src]
        for r in dst:
            if r:
                state[r] = {i}
        if pending is not None:
            targets = [(t, None) for t in pending]
            if words[i - 1] >> 26 == 3:
                values.extend(state[r] for r in abi[i - 1])
                for r in (*range(1, 16), 24, 25, 31, *range(32, 52), 64, 65):
                    state[r] = {10000 + i * 66 + r}
            if not pending:
                assert i == 1142
                values.extend(state[r] for r in (16, 17, 29, 52, 54, 56))
        elif op == 3:
            targets = [(i + 1, (i + 2,))]
        elif op == 0 and x & 63 == 8:
            targets = [(i + 1, ())]
        elif op in (1, 4, 5, 20, 21, 23) or op == 17 and x >> 21 & 31 == 8:
            dest = i + 1 + ((x & 65535) ^ 32768) - 32768
            likely = op in (20, 21, 23) or op == 17 and x >> 17 & 1
            always = op == 4 and x >> 16 & 1023 == 0
            targets = [(i + 1, (dest,) if likely or always else (dest, i + 2))]
            if likely:
                targets.append((i + 2, None))
        else:
            targets = [(i + 1, None)]
        reads[key] = values
        for t in targets:
            old = incoming.setdefault(t, {})
            if any(not s <= old.get(r, set()) for r, s in state.items()):
                for r, s in state.items():
                    old[r] = old.get(r, set()) | s
                todo.append(t)
    return reads


def merge(trace):
    result = {}
    for (i, _), operands_ in trace.items():
        dest = result.setdefault(i, [set() for _ in operands_])
        assert len(dest) == len(operands_)
        for r, defs in zip(dest, operands_):
            r.update(defs)
    return result


abi = {
    28: [4],
    34: [4, 5],
    81: [],
    306: [44],
    340: [44],
    375: [44, 46],
    406: [44, 46],
    497: [44],
    500: [44],
    681: [],
    693: [],
    706: [],
    726: [44],
    737: [44],
    817: [],
    1005: [44],
    1133: [4, 5, 6, 7],
}


def shifts(w):
    o = w >> 26
    if o == 0:
        if w & 63 == 8:
            return [21], []
        if w & 63 == 16:
            return [None], [11]
        if w & 63 == 27:
            return [21, 16], [None]
        return ([16] if not w & 63 else [21, 16]), [11]
    if o in (1, 23):
        return [21], []
    if o == 3:
        return [], [None]
    if o in (4, 5, 20, 21, 40, 41, 43, 57, 61):
        return [21, 16], []
    if o == 15:
        return [], [16]
    if o == 17:
        if w >> 21 & 31 == 4:
            return [16], [11]
        if w >> 21 & 31 == 8:
            return [None], []
        return ([11, 16] if w & 63 < 4 or w & 63 >= 48 else [11]), [
            None if w & 63 >= 48 else 6
        ]
    return [21], [16]


def locations(words, uses):
    for i in sorted(uses):
        x = words[i]
        src, dest = operands(x)
        ss, dd = shifts(x)
        assert len(ss) == len(src) and len(dd) == len(dest)
        for k, (reg, bit) in enumerate(zip(src, ss)):
            yield i, bit, reg, uses[i][k]
        for reg, bit in zip(dest, dd):
            yield i, bit, reg, {i}


def apply(words, plan):
    out = list(words)
    uses = merge(flow(words))
    for i, bit, reg, defs in locations(words, uses):
        if not defs.intersection(plan):
            continue
        new = {plan.get(v, reg) for v in defs}
        assert len(new) == 1 and bit is not None
        r = new.pop()
        assert 1 <= reg <= 15 or reg in (24, 25) or 32 <= reg <= 56 and reg % 2 == 0
        assert 1 <= r <= 15 or r in (24, 25, 31) or 32 <= r <= 56 and r % 2 == 0
        assert reg // 32 == r // 32 and out[i] >> bit & 31 == reg % 32
        out[i] = (out[i] & ~(31 << bit)) | ((r % 32) << bit)
    return out


def checked(words, plan):
    reached = merge(flow(words))
    assert set(i for i, x in enumerate(words) if x >> 26 == 3) == set(abi)
    out = apply(words, plan)
    assert flow(out) == flow(words)
    for i, (x, y) in enumerate(zip(words, out)):
        if x != y:
            assert i in reached and x >> 26 not in (53, 61, 3)
            assert shifts(x) == shifts(y)
            assert operands(x) != operands(y)
            assert x >> 26 == y >> 26
            if x >> 26 not in (0, 17):
                assert (x & 65535) == (y & 65535)
            if x >> 26 == 17:
                assert x & 0xFFE0003F == y & 0xFFE0003F
            if x >> 26 == 0:
                assert x & 2047 == y & 2047
    return out


def schedule(words, refs):
    # All indices refer to the original compact function. Preserve every word.
    order = list(range(1143))
    order[90], order[92] = 92, 90
    order[509:640] = [
        *range(510, 518),
        520,
        518,
        522,
        519,
        521,
        *range(524, 610),
        509,
        *range(610, 640),
        523,
    ]
    assert (
        sorted(order) == list(range(1143)) and order[608] == 509 and order[639] == 523
    )
    position = {old: new for new, old in enumerate(order)}
    assert words[523] == 0 and words[509] == 0x27A600FC
    assert words[91] >> 26 == 5
    assert all(
        words[i] >> 26 == op
        for i, op in [(518, 49), (519, 57), (520, 49), (521, 49), (522, 17)]
    )
    assert all(position[i] == i for i in abi)
    moved = {4 * position[k // 4]: v for k, v in refs.items()}
    out = []
    for j, i in enumerate(order):
        x = words[i]
        op = x >> 26
        if op in (1, 4, 5, 20, 21, 23) or op == 17 and x >> 21 & 31 == 8:
            dest = i + 1 + ((x & 65535) ^ 32768) - 32768
            new = position[520 if dest == 518 else dest]
            assert dest not in (90, 92, 509, 519, 520, 521, 522, 523)
            assert i == 91 or position[i + 1] == j + 1
            x = (x & 0xFFFF0000) | ((new - j - 1) & 65535)
        out.append(x)
    before = merge(flow(words))
    after = merge(flow(out))
    assert set(after) == {position[i] for i in before}
    for i, reads in before.items():
        assert [{position.get(v, v) for v in vals} for vals in reads] == after[
            position[i]
        ], i
    return tuple(out), moved


def loop(w):
    # From the first point cursor to a cursor one point ahead.
    s = list(w)
    order = list(range(len(w)))

    def imm(i, n):
        assert -32768 <= n <= 32767
        s[i] = s[i] & 0xFFFF0000 | n & 65535

    def base(i, r):
        s[i] = (s[i] & ~(31 << 21)) | r << 21

    def offset(i):
        return ((s[i] & 65535) ^ 32768) - 32768

    assert s[859] == 0x02201025
    s[859] = (9 << 26) | (17 << 21) | (2 << 16) | 12
    for i in range(860, 1130):
        x = s[i]
        if x >> 26 in (49, 57) and x >> 21 & 31 == 2 and i != 1114:
            assert offset(i) in (0, 4, 8, 12, 16, 20)
            imm(i, offset(i) - 12)
    assert offset(856) == 252
    imm(856, 264)
    for i in [861, 870, 878]:
        assert s[i] >> 21 & 31 == 4
        imm(i, offset(i) - 12)
    # Reassign the six word spills across the angle call in pairs.
    for save, load, old, slot in [
        (980, 1023, 332, 84),
        (981, 1022, 80, 64),
        (982, 1021, 84, 68),
        (983, 1020, 100, 88),
        (984, 1019, 136, 72),
        (987, 1018, 72, 80),
    ]:
        assert (offset(save), offset(load)) == (old, old)
        assert s[save] >> 26 == 43 and s[load] >> 26 == 35
        imm(save, slot)
        imm(load, slot)
    # The index and the byte offset advance in lockstep. Change both tests together.
    assert offset(1071) == 4
    imm(1071, 16)
    # Use offset, not index, at both branches.
    base(882, 7)
    base(1128, 7)
    # Build the indexed state pointer before advancing the current point.
    # Load next X first, including in the likely slot on the frozen path.
    order[961:963] = [962, 961]
    for i in (926, 929):
        assert offset(i) + i + 1 in (962, 963)
        imm(i, offset(i) - 1)
    order[1003:1005] = [1004, 1003]
    order[1067:1074] = [1123, 1068, 1069, 1070, 1074, 1071, 1073]
    order[1074] = 1072
    order[1075] = 1067
    order[1088:1128] = [
        1075,
        *range(1088, 1110),
        1118,
        1110,
        1112,
        1121,
        1111,
        1113,
        1114,
        1115,
        1116,
        1117,
        1119,
        1122,
        1120,
        1124,
        1125,
        1126,
        1127,
    ]
    assert sorted(order) == list(range(1143))
    # Access length[j] and points[j] using the same computed addresses as the Z update.
    assert offset(1111) == -4 and offset(1114) == -8
    base(1111, 4)
    imm(1111, 0)
    base(1114, 3)
    imm(1114, 4)
    # Register allocation for loop cursors.
    regs = {
        841: 9,
        855: 5,
        856: 6,
        857: 7,
        858: 8,
        867: 3,
        874: 3,
        1020: 6,
        1021: 7,
        1022: 8,
        1066: 25,
        1067: 9,
        1072: 6,
        1074: 7,
        1075: 8,
        1081: 5,
        1121: 4,
        1123: 3,
    }
    before = merge(flow(w))
    for i, bit, r, defs in locations(w, before):
        if i in [882, 1128, 1111, 1114] and bit == 21:
            continue
        if not defs.intersection(regs):
            continue
        new = {regs.get(j, r) for j in defs}
        assert len(new) == 1 and bit != None, (i, defs)
        s[i] = (s[i] & ~(31 << bit)) | (new.pop() << bit)
    # Reverse operands only on commutative single-precision operations.
    for i in (999, 1006, 1116, 1127):
        x = s[i]
        assert x & 0xFFE0003F in (0x46000000, 0x46000002)
        s[i] = (x & ~0x1FF800) | ((x >> 16 & 31) << 11) | ((x >> 11 & 31) << 16)
    dest = [s[i] for i in order]
    pos = {j: i for i, j in enumerate(order)}
    after = merge(flow(dest))
    for i, reads in before.items():
        expected = [{pos.get(v, v) for v in r} for r in reads]
        if i in (999, 1006, 1116, 1127):
            expected[:2] = expected[1::-1]
        if i == 963:
            expected = [{930, 961}, {962}]
        if i == 859:
            expected = expected[:1]
        if i == 882:
            expected[0] = {pos[857], pos[1074]}
        if i == 1128:
            expected[0] = {pos[1074]}
        if i == 1111:
            expected[0] = {pos[1121]}
        if i == 1114:
            expected[0] = {pos[1123]}
        assert expected == after[pos[i]], (i, pos[i], expected, after[pos[i]])
    return dest


def finish(w):
    t = loop(w)
    z = apply(t, floats)
    assert flow(z) == flow(t)
    return tuple(z)


def vector(w):
    # Reschedule the vector expression DAG and rematerialize local loads
    # instead of retaining the input components in spill slots.
    z = list(w)
    assert w[839] >> 26 == 57 and w[839] & 65535 == 164 and w[850] & 65535 == 164
    assert w[840] >> 26 == 5 and w[840] & 65535 == 10
    z[839] = w[856]
    z[855:857] = [w[859], w[855]]

    # First index is an old instruction, the remaining indices are FP register
    # allocation (destination followed by ordered source registers).
    def reg(x, bit, r):
        return x & ~(31 << bit) | r << bit

    def emit(i, *fp):
        x = w[i]
        if not fp:
            return x
        if x >> 26 in (49, 57):
            assert len(fp) == 1
            return reg(x, 16, fp[0])
        assert x >> 21 == 0x230
        for r, bit in zip(fp, [6, 11, 16]):
            x = reg(x, bit, r)
        return x

    body = [
        emit(860),
        emit(861, 4),
        emit(863, 6),
        emit(870, 8),
        emit(864, 10, 4, 12),
        emit(862, 4),
        emit(867),
        emit(868),
        emit(874),
        emit(871, 22, 10, 6),
        emit(875, 10, 8, 4),
        emit(878, 8),
        emit(866, 6),
        emit(880, 4, 8, 12),
        emit(879, 20, 10, 6),
        emit(876, 10),
        emit(882),
        emit(883, 18, 4, 10),
    ]
    for i in (861, 871, 874):
        j = i - 859
        body[j] = reg(body[j], 21, 2) & 0xFFFF0000 | ((body[j] - 12) & 65535)
    for start, regs in [(884, (6, 8, 4)), (891, (10, 6, 8))]:
        body.extend(emit(start + k, r) for k, r in enumerate(regs))
        for k, r in enumerate((22, 20, 18)):
            if k == 2 and start == 884:
                body.append(emit(889))
            body.append(
                emit(
                    start + 3 + k + (1 if k == 2 and start == 884 else 0), r, r, regs[k]
                )
            )
    body.extend(
        [
            emit(897, 4, 22, 22),
            0,
            emit(899, 10, 20, 20),
            emit(900, 6, 4, 10),
            emit(901, 8, 18, 18),
            emit(898, 4),
            emit(902, 0, 6, 8),
            emit(863, 8),
            emit(903),
            emit(904),
            emit(905, 22, 22, 2),
            emit(906),
            emit(907),
            emit(908),
            emit(909),
            emit(910),
            emit(911, 10, 4, 22),
            emit(912),
            emit(913, 6, 10, 12),
            emit(916, 4, 6, 8),
            emit(919, 4),
            emit(898, 10),
            emit(862, 8),
            emit(915, 6, 10, 20),
            0,
            emit(917, 10, 6, 8),
            emit(866, 6),
            emit(920, 8, 10, 6),
            emit(922, 8),
            emit(898, 10),
            emit(860, 8),
            emit(921, 6, 10, 18),
            0,
            emit(924, 10, 6, 8),
            emit(876, 6),
            emit(925, 8, 10, 6),
        ]
    )
    assert len(body) == 67
    z[859:926] = body
    z[934] = emit(934, 0, 4, 12)
    z[951] = emit(951, 16)
    z[955] = emit(955, 0, 6, 16)
    z[959] = emit(959, 4, 16, 0)
    z[999] = emit(999, 10, 22, 8)
    assert 1129 + ((w[1128] & 65535) - 65536) == 860
    z[1128] -= 1
    return tuple(z)


def prefix(w, rel):
    z = list(w)
    rr = dict(rel)

    def reg(x, bit, r):
        return x & ~(31 << bit) | r << bit

    def rs(x, r):
        return reg(x, 21, r)

    def rt(x, r):
        return reg(x, 16, r)

    def rd(x, r):
        return reg(x, 11, r)

    def target(i, j, x):
        return (x & 0xFFFF0000) | ((j - i - 1) & 65535)

    # Split each reset-byte base into separate HI/LO pairs per memory access.
    # Keep the relocation addends and fold the ADDIU into LBU and SB.
    def fold(high, low, op, hi, lo, base, value):
        assert rel[4 * high] == [("R_MIPS_HI16", "D_800C4000")]
        assert rel[4 * low] == [("R_MIPS_LO16", "D_800C4000")]
        assert w[op] >> 26 in (36, 40) and w[op] & 65535 == 0 and w[low] >> 26 == 9
        z[hi] = rt(w[high], base)
        z[lo] = rt(rs(w[op], base), value) | (w[low] & 65535)
        rr[4 * hi] = rel[4 * high]
        rr[4 * lo] = rel[4 * low]

    for i in [37, 40, 41, 43, 62]:
        rr.pop(4 * i)
    fold(37, 40, 51, 38, 50, 3, 3)
    fold(41, 43, 44, 42, 43, 25, 25)
    fold(41, 43, 49, 46, 49, 1, 15)
    fold(37, 40, 58, 58, 59, 1, 25)
    z[37] = w[38]
    z[40] = rt(w[50], 14)
    z[41] = rt(w[42], 14)
    z[44] = rt(w[45], 15)
    z[45] = rd(rs(rt(w[46], 15), 14), 24)
    z[47] = rs(rt(w[47], 24), 25)
    z[51] = rt(w[52], 25)
    z[52] = rt(rs(w[53], 14), 25)
    z[53] = rd(w[54], 24)
    z[54] = target(54, 62, rs(w[55], 24))
    z[55] = w[62]
    rr[4 * 55] = rel[4 * 62]
    z[60] = target(60, 63, w[59])
    z[61] = w[60]
    z[62] = w[61]
    # Reassign temporaries in the compiler's skipped matrix-loop prologue
    # and redundant clamp moves. No live use may enter these positions.
    skipped = [121, 122, 123, 124, 130, 131, 142, 143, 432, 555]
    assert set(skipped).isdisjoint(merge(flow(w)))
    z[121] = rd(w[121], 14)
    z[122] = rd(rs(w[122], 14), 14)
    z[123] = rd(rt(w[123], 14), 14)
    z[124] = rt(w[124], 14)
    for i in [130, 142]:
        z[i] = rt(w[i], 24)
        z[i + 1] = rs(w[i + 1], 24)
    for i in [432, 555]:
        z[i] = rd(w[i], 4)
    # Hoist the profile high halves into available branch slots and
    # put the index initializer into the shared direct/delay entry.
    z[592:599] = [
        w[596],
        target(593, 597, w[592]),
        w[593],
        target(595, 600, w[594]),
        w[595],
        w[597],
        w[598],
    ]
    z[601] = w[610]
    z[604] = rt(w[601], 3)
    z[605] = rd(rt(w[604], 3), 14)
    z[606] = rd(rs(rt(w[605], 3), 14), 14)
    z[607] = rd(rt(w[606], 14), 14)
    z[608] = rt(w[608], 24)
    z[609] = w[607]
    z[610] = rs(rt(w[609], 24), 14)
    z[611:616] = [w[615], *w[611:615]]
    for old, n in [(596, 592), (610, 601), (615, 611)]:
        rr[n * 4] = rr.pop(old * 4)
    # f20 has exactly one reaching definition: mtc1 zero,f20.
    assert merge(flow(w))[638] == [{89}] and w[89] == 0x4480A000
    assert w[638] >> 11 & 31 == 20 and w[638] & 63 == 6
    z[638] = rd(w[89], w[638] >> 6 & 31)
    return tuple(z), dict(sorted(rr.items()))


plan = {
    i: r
    for r, sites in {
        1: [43],
        2: [548, 574],
        3: [94, 254, 573, 577, 590],
        4: [502],
        5: [1019],
        6: [92, 265, 609],
        9: [1023],
        10: [868, 1024],
        11: [852, 854, 1012, 1017],
        12: [60, 61, 66, 70, 86, 311, 345, 386, 413, 509, 714, 755, 822, 1025],
        13: [109, 110, 503, 507, 708, 712, 751, 754, 823, 826, 1013, 1016],
        14: [9, 10, 62, 63, 95, 100, 176, 215, 258, 263, 392, 394],
        15: [30, 47, 56, 85, 96, 155, 156, 157, 194, 233, 313, 314, 419],
        24: [8, 36, 67, 101, 185, 224, 308, 309, 416],
        25: [
            11,
            12,
            13,
            14,
            15,
            16,
            17,
            18,
            19,
            46,
            57,
            72,
            88,
            112,
            166,
            204,
            259,
            260,
            353,
            541,
            569,
            1063,
            1065,
        ],
        31: [504, 506, 709, 711, 752, 753, 824, 825, 1014, 1015],
        32: [470, 934, 936, 946, 948, 955, 957, 1011, 1046, 1051, 1056],
        34: [1039],
        36: [
            76,
            249,
            292,
            317,
            330,
            336,
            342,
            382,
            398,
            429,
            481,
            517,
            528,
            532,
            552,
            582,
            633,
            645,
            650,
            655,
            660,
            664,
            699,
            722,
            734,
            741,
            750,
            762,
            768,
            795,
            804,
            846,
            947,
            959,
            966,
            997,
            1034,
            1058,
            1069,
            1079,
            1119,
        ],
        38: [
            111,
            251,
            297,
            320,
            334,
            343,
            347,
            385,
            402,
            861,
            885,
            967,
            990,
            1048,
            1055,
            1127,
        ],
        40: [395, 417, 862, 886, 963, 1001, 1008, 1057, 1064, 1078, 1120],
        42: [
            73,
            116,
            246,
            291,
            302,
            328,
            337,
            344,
            358,
            469,
            480,
            524,
            529,
            534,
            567,
            587,
            625,
            627,
            637,
            640,
            644,
            652,
            654,
            662,
            686,
            703,
            729,
            735,
            744,
            758,
            765,
            778,
            802,
            807,
            848,
            911,
            935,
            950,
            999,
            1004,
            1032,
            1038,
            1047,
            1060,
            1070,
            1122,
        ],
        44: [931, 1043],
        46: [939, 1044],
        48: [1045],
    }.items()
    for i in sites
}
floats = {
    i: r
    for r, sites in {
        34: [992],
        36: [969, 975, 1084, 1100, 1105, 1115, 1118, 1125],
        38: [962, 971, 988, 995, 1003, 1124],
        40: [970, 974, 985, 993, 1083, 1089, 1096, 1107, 1116, 1119],
        42: [930, 961, 1004, 1082, 1087, 1090, 1106, 1109, 1113, 1126],
    }.items()
    for i in sites
}


def normalize(raw, refs):
    if not __debug__:
        raise RuntimeError("Assertions are required for this audit")
    if (
        hashlib.sha256(raw).hexdigest()
        != "e651e6e339cfe09392241dc59114c2261e5da03df6802070f968a75976b389dc"
    ):
        raise ValueError("unexpected chain updater code")
    if (
        hashlib.sha256(json.dumps(sorted(refs.items())).encode()).hexdigest()
        != "1837b9a72da6ecfef7b20739713b7d4d3b00c69f7a327abfa83fb05255b32c1e"
    ):
        raise ValueError("unexpected chain updater references")
    b, moved = schedule(struct.unpack(">1143I", raw), refs)
    out = checked(b, plan)
    assert out[1] == 0xAFBF0034 and out[1135] == 0x8FBF0034 and out[1141] == 0x03E00008
    assert all(
        out[i + 1] == b[i + 1] or 31 not in sum(operands(out[i + 1]), []) for i in abi
    )
    assert all(1 < i < 1135 and i not in abi for i, r in plan.items() if r == 31)
    assert all(
        x == y for i, (x, y) in enumerate(zip(out, b)) if 31 in sum(operands(y), [])
    )
    assert [k // 4 for k in sorted(moved) if 859 <= k // 4 < 926] == [867, 874]
    moved[865 * 4] = moved.pop(867 * 4)
    moved[867 * 4] = moved.pop(874 * 4)

    result, bindings = prefix(vector(finish(out)), moved)
    return struct.pack(">1143I", *result), bindings


def guard_rows(raw, refs):
    dst, r2 = normalize(raw, refs)

    def ref(r, i):
        return ":".join(r[i][0]) if i in r else "-"

    for i in range(0, len(dst), 4):
        if raw[i : i + 4] == dst[i : i + 4] and refs.get(i) == r2.get(i):
            continue
        note = next(
            t
            for limit, t in [
                (64, "Fold reset mask addresses and schedule slot loads"),
                (501, "Allocate chain state registers and schedule force cursor"),
                (640, "Schedule chain profile and camera loads"),
                (837, "Allocate idle swing registers"),
                (
                    926,
                    "Rebase force and point cursors and rematerialize component loads",
                ),
                (1143, "Schedule segment normalization and relocate angle call spills"),
            ]
            if i // 4 < limit
        )
        yield (
            ",".join(
                [
                    "generated_68C70",
                    name,
                    f"0x{i:03X}",
                    "0x" + raw[i : i + 4].hex().upper(),
                    "0x" + dst[i : i + 4].hex().upper(),
                    ref(refs, i),
                    ref(r2, i),
                    note,
                    "",
                    "",
                    "false",
                ]
            )
        )


# Symbolically interpret the tail with distinct input variables per address.
# Valid actor, state, stack and globals are disjoint. The angle helper is pure.


def interpret(w, original, intern, mode, flags, reset, angles, length):
    sp0 = 0x80700000
    st = 0x80300000
    actor = 0x800CC2D0
    r = {
        0: 0,
        16: actor,
        17: st,
        29: sp0,
        11 if original else 12: reset,
        12 if original else 13: 0x800C4008,
        13 if original else 31: 0x800BEA0C,
    }
    f = {20: 0}
    mem = {
        sp0 + 160: mode,
        sp0 + 144: length,
        sp0 + 336: 3,
        0x800BEAC0: flags & 1,
        0x800BEA0C: flags >> 1,
    }
    events = []
    loads = set()
    taken = None
    pc = 837
    iteration = 0
    for _ in range(1800):
        i = pc
        x = w[i]
        o = x >> 26
        a = x >> 21 & 31
        b = x >> 16 & 31
        c = x >> 11 & 31
        d = x >> 6 & 31
        fn = x & 63
        off = ((x & 65535) ^ 32768) - 32768
        pc = i + 1 if taken is None else taken
        taken = None
        if i == 1007:
            events.append(("angle", f[12]))
            f = {k: v for k, v in f.items() if k >= 20}
            f[0] = ("response", iteration)
            iteration += 1
            r = {k: v for k, v in r.items() if k == 0 or 16 <= k <= 23 or k == 29}
        if i == 1133:
            assert iteration == 4 and r[4] == 3 and r[5] == mode and r[17] == st
            events.append(("blend", r[6] if mode == 2 else None))
            return events, loads
        if not x:
            continue
        if o in (35, 36, 49, 43, 57):
            address = (r[a] + off) & 0xFFFFFFFF
            if o in (43, 57):
                value = (r if o == 43 else f)[b]
                mem[address] = value
                if not sp0 <= address < sp0 + 336:
                    events.append((address, value))
            else:
                if not sp0 <= address < sp0 + 340 or sp0 + 252 <= address < sp0 + 312:
                    loads.add((address, o))
                (f if o == 49 else r)[b] = mem.get(address, ("input", address))
        elif o == 15:
            r[b] = (x & 65535) << 16
        elif o == 9:
            r[b] = (r[a] + off) & 0xFFFFFFFF
        elif o == 0:
            if fn == 0:
                r[c] = r[b] << d
            elif fn == 33:
                r[c] = r[a] + r[b]
            elif fn == 35:
                r[c] = r[a] - r[b] if isinstance(r[b], int) else ("diff", r[a], r[b])
            elif fn == 37:
                r[c] = r[a] | r[b]
            else:
                raise ValueError(i)
        elif o in (4, 5, 20, 21) or o == 17 and a == 8:
            if o == 17:
                assert i == 1037 and b == 2
                cond = not (angles >> (iteration - 1) & 1)
            else:
                cond = (r[a] == r[b]) ^ (o in (5, 21))
            if cond:
                taken = i + 1 + off
            elif o in (20, 21, 17):
                pc += 1
        elif o == 3:
            assert i == 1005
        elif o == 17:
            if a == 4:
                f[c] = r[b]
            elif fn == 60:
                events.append(("compare", f[c], f[b]))
            elif fn == 6:
                f[d] = f[c]
            elif fn in (4, 5, 32):
                f[d] = (fn, f[c])
            elif fn in (0, 1, 2, 3):
                operands_ = (f[c], f[b])
                if fn in (0, 2):
                    operands_ = tuple(sorted(operands_, key=repr))
                f[d] = (fn, *operands_)
            else:
                raise ValueError(i)
            if a != 4 and fn != 60:
                f[d] = ("id", intern.setdefault(f[d], len(intern)))
        else:
            raise ValueError((i, hex(x)))
    raise AssertionError("loop did not finish")


def certify(w, v):
    count = 0
    for args in product(
        (1, 2), range(4), range(2), range(16), (0x800986F0, 0x80098700)
    ):
        intern = {}
        before, reads = interpret(w, True, intern, *args)
        after, access = interpret(v, False, intern, *args)
        assert reads == access, (args, reads ^ access)
        assert before == after, (
            args,
            [i for i, (x, y) in enumerate(zip(before, after)) if x != y][:5],
        )
        count += 1
    print(count, "tail scenarios passed", flush=True)
