"""Regenerate the multiplayer HUD ledger from the unpatched IDO owner object.

Keep relocation origins with the rescheduled instructions. Check register
inputs across both switches and all helper calls before emitting any rows.
"""

from collections import defaultdict, deque
import struct, hashlib


def rows(raw, refs):
    assert (
        hashlib.sha256(raw).hexdigest()
        == "a1c9205d5e96c999130416e71a3fe83b7f9778773b37f80f631716c50dc03f1c"
    )
    assert (
        hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        == "6867fdb82047d78304e0abea133c7bb7c245cd93850fe192d32b88477511b28d"
    )
    src = struct.unpack(">1995I", raw)
    w = list(src)
    order = list(range(len(w)))

    def perm(*pos):
        # Move the last word in front of the other independent words.
        for a in (w, order):
            for i, v in zip(pos, [a[j] for j in (pos[-1], *pos[:-1])]):
                a[i] = v

    def rename(old, new, fields):
        for i, shifts in fields.items():
            for s in shifts:
                assert w[i] >> s & 31 == old, (i, s, old)
                w[i] ^= (old ^ new) << s

    rs = (21,)
    rt = (16,)
    rd = (11,)
    both = (21, 16)
    # Two delay slots execute on both paths. Their assignments commute.
    perm(46, 47, 48, 50)
    perm(137, 138, 139, 140)
    # Texture-image constant and viewport top have disjoint register assignments.
    rename(20, 21, {163: rt, 201: rt})
    rename(21, 20, {186: rt, 303: rt, 304: rt, 407: rs, 463: rs})
    perm(190, 191, 192)
    # Separate Gfx command pointers. Swap the independent color and opcode stores.
    rename(2, 3, {253: rd, 255: rs, 256: rs})
    rename(2, 4, {258: rd, 261: rs, 262: rs})
    perm(259, 260)
    perm(261, 262)
    # T coordinate and first half-command pointer.
    rename(11, 9, {275: rt, 277: (21, 11), 279: both, 282: rt, 286: rd, 393: rs})
    rename(12, 11, {295: rd, 402: rt})
    rename(9, 12, {336: rd, 338: rs, 398: rs})
    perm(276, 277)
    perm(284, 286)
    # Clipped X and Y.
    rename(7, 5, {302: rd, 316: rt, 318: rd, 339: rs, 344: rs, 354: rs})
    rename(5, 7, {324: rd, 325: rt, 327: rd, 371: rs, 382: rs})

    # Reallocate divisor, top edge, itemActor and itemState.
    rename(
        20, 21, {490: rt, 554: rs, 620: rt, 632: rs, 636: rs, 681: rt, 697: rs, 701: rs}
    )
    rename(21, 20, {525: rt, 667: rt, 751: rt, 797: rt})
    rename(5, 31, {530: rd, 531: rs, 532: rs, 571: rs, 575: rs, 596: rs})
    rename(4, 5, {531: rt, 534: rs, 580: rs})
    # IDO orders the arguments to the two sums in reverse.
    for i in (506, 515):
        assert (w[i] >> 11) & 1023 == 18 and (w[i] & 63) == 0
        w[i] ^= (18 << 16) | (18 << 11)
    rename(7, 19, {624: rd, 626: rt, 628: rd, 664: rt, 675: rs, 717: both})
    rename(10, 7, {641: rd, 642: both, 646: rt, 648: rd, 651: rt, 657: both, 668: rt})
    rename(24, 11, {713: rd, 714: rt})
    rename(15, 24, {602: rt, 720: rt, 721: rs})
    rename(25, 15, {722: rt, 723: rs})
    # Rotate t6,t7,t8,t9 in the meter. Only act on real register fields.
    for i in range(732, 842):
        v = w[i]
        op = v >> 26
        if op == 3:
            continue
        for s in ((21, 16, 11) if op == 0 else (21, 16)):
            r = (v >> s) & 31
            if r in [14, 15, 24, 25]:
                w[i] ^= (r ^ {14: 25, 15: 24, 24: 14, 25: 15}[r]) << s

    labels = order.copy()
    a = w.copy()
    order = list(range(len(a)))

    def put(i, j):
        w[i] = a[j]
        order[i] = j

    def regs(i, j, m):
        put(i, j)
        v = w[i]
        op = v >> 26
        fields = (
            (21, 16, 11)
            if not op
            else (16,) if op == 17 else (21,) if op in (1, 49, 57) else (21, 16)
        )
        for s in fields:
            r = v >> s & 31
            if r in m:
                w[i] ^= (r ^ m[r]) << s

    def imm(i, x):
        w[i] = (w[i] & ~65535) | (x & 65535)

    def jump(i, t):
        imm(i, t - i - 1)

    def stack(i, j, r, slot):
        assert a[j] >> 21 & 31 == 29 and a[j] >> 26 in (35, 43)
        regs(i, j, {a[j] >> 16 & 31: r})
        imm(i, slot)

    def flip(i):
        v = w[i]
        q = (v >> 21 ^ v >> 16) & 31
        w[i] ^= (q << 21) | (q << 16)

    for i in range(845, 856):
        regs(i, i, {14: 25, 20: 21, 25: 6})
    # Spill barShift on the loop back out, with the separate IDO local.
    stack(860, 981, 22, 0x21C)
    for i in range(861, 896):
        regs(i, i, {24: 15, 15: 14, 14: 24, 5: 31, 10: 11, 17: 20, 7: 8, 22: 18, 19: 3})
    jump(864, 1062)
    jump(894, 936)
    regs(896, 896, {5: 31, 4: 5})
    regs(897, 898, {4: 5, 3: 17})
    regs(898, 899, {3: 17, 24: 15})
    # Fold the redundant flags copy. Speculate the second mask on just the taken path.
    regs(899, 900, {24: 15})
    w[899] |= 16 << 26
    jump(899, 905)
    regs(900, 904, {2: 17, 15: 14})
    regs(901, 903, {22: 18})
    regs(903, 897, {18: 22})
    for i in range(904, 922):
        regs(i, i, {2: 17, 15: 14, 14: 24, 20: 21, 22: 18, 18: 22})
    jump(919, 965)
    jump(921, 965)
    # Sink the width base and share the per-player pointer across the two shifts.
    regs(922, 860, {8: 15})
    regs(923, 923, {24: 14})
    regs(924, 925, {24: 14})
    regs(925, 924, {18: 22})
    jump(925, 931)
    regs(926, 927, {25: 4, 8: 15})
    flip(926)
    regs(927, 926, {15: 24, 4: 5})
    regs(928, 928, {15: 24, 18: 22, 14: 25})
    jump(929, 965)
    regs(930, 930, {14: 25, 25: 4})
    regs(931, 931, {24: 15, 4: 5})
    regs(932, 932, {15: 14, 18: 22})
    regs(933, 934, {24: 15, 15: 14, 14: 24})
    put(934, 935)
    jump(934, 965)
    regs(935, 936, {14: 24, 25: 4})
    regs(936, 937, {2: 5, 5: 31})
    regs(937, 965, {19: 3, 20: 21})
    for i in range(938, 949):
        regs(i, i, {2: 5, 21: 25, 24: 15, 15: 14})
    put(943, 922)
    for i in range(950, 960):
        regs(i, i, {22: 18, 7: 8, 2: 5, 14: 24})
    regs(960, 960, {24: 15, 8: 29})
    regs(961, 961, {15: 14})
    regs(962, 962, {14: 24})
    regs(963, 963, {24: 15})
    imm(963, a[860] & 65535)
    regs(964, 964, {15: 14})
    for i in range(965, 974):
        regs(i, i + 1, {22: 18, 14: 24})
    jump(965, 1062)
    jump(967, 986)
    # Caller spill slots for row bias, count and right coordinate.
    for i, j, r, slot in [
        (974, 975, 3, 0x168),
        (975, 975, 8, 0x254),
        (976, 976, 11, 0x23C),
        (981, 981, 3, 0x168),
        (982, 981, 8, 0x254),
        (983, 983, 11, 0x23C),
    ]:
        stack(i, j, r, slot)

    # The divisor is a constant 3. Keep both compiler-generated trap checks.
    regs(986, 986, {22: 18, 20: 21})
    regs(987, 1000, {14: 24})
    regs(988, 987, {9: 10})
    regs(989, 1006, {24: 15})
    for i, j in enumerate([988, 998, 1001, 1004], 990):
        regs(i, j, {24: 14, 9: 10})
    regs(994, 1011, {6: 19, 10: 11, 24: 15})
    for i in range(995, 1004):
        regs(i, i - 6, {20: 21, 22: 18})
    jump(995, 998)
    jump(999, 1004)
    jump(1001, 1004)
    regs(1004, 999, {22: 18})
    for i, j in [(1005, 1002), (1006, 1003)]:
        regs(i, j, {14: 24, 22: 18})
    regs(1007, 1005, {15: 25, 24: 14})
    regs(1008, 1009, {9: 10, 15: 25})
    for i, j in [(1009, 1007), (1010, 1008), (1011, 1010)]:
        regs(i, j, {11: 9, 14: 24, 19: 3, 25: 15})
    for i in range(1012, 1060):
        j = {1013: 1014, 1014: 1013}.get(i, i)
        regs(i, j, {15: 14, 14: 24, 24: 15, 6: 19, 7: 8, 22: 18, 17: 20, 9: 10, 11: 9})
    for i in [1060, 1061]:
        regs(i, i, {25: 6})
    regs(1063, 1064, {25: 6})
    put(1064, 1065)
    w[1064] ^= 16 << 26
    jump(1064, 861)
    put(1065, 1063)
    stack(1066, 975, 22, 0x21C)

    for i in range(845, 1067):
        labels[i] = order[i]
    for k in [860, 904, 943, 974, 981, 1066]:
        labels[k] = 3000 + k

    def seq(start, ids, m):
        for i, j in enumerate(ids, start):
            regs(i, j, m)

    def span(lo, hi, m):
        seq(lo, range(lo, hi), m)

    # Four independent display commands. Pull player reset into the mode test.
    seq(1067, [1067, 1069, 1071, 1070, 1076, 1072, 1073, 1074], {3: 25, 14: 24, 15: 14})
    seq(1075, [1075, 1077, 1078, 1079, 1080, 1081, 1082], {2: 3, 24: 15, 15: 14})
    seq(1082, [1083, 1085, 1084, 1087, 1086, 1089, 1088, 1090], {2: 4, 14: 24})
    seq(1090, [1091, 1092, 1093, 1094, 1096, 1097, 1099], {2: 5, 24: 15, 15: 14})
    seq(
        1097,
        [1067, 1095, 1068, 1098, 1103, 1100, 1101, 1102, 1104, 1108, 1109, 1107, 1105],
        {3: 25, 5: 6, 8: 17, 9: 8, 25: 4},
    )
    jump(1100, 1104)
    jump(1102, 1105)
    jump(1108, 1151)
    # player was just zeroed, so no pointer offset is needed.
    rot = {14: 24, 15: 14, 24: 15}
    span(1111, 1152, {**rot, 5: 6, 6: 5, 9: 8, 8: 17, 17: 21, 10: 19})
    seq(1153, [1155, 1154, 1156, 1157, 1159, 1158, 1153], rot)
    jump(1154, 1397)
    span(1160, 1204, rot)
    span(1204, 1208, {2: 4})
    span(1208, 1215, {**rot, 2: 5})
    seq(
        1215,
        [1218, 1215, 1216, 1217, 1220, 1219, 1251, 1223, 1221],
        {5: 6, 20: 31, 22: 18},
    )
    regs(1221, 1251, {1: 22})
    regs(1222, 1223, {1: 20})
    jump(1220, 1397)
    seq(
        1224,
        [1222, 1224, 1226, 1225, 1227, 1228, 1229, 1230, 1231, 1232, 1233, 1234, 1235],
        {4: 5, 20: 31, 14: 24, 21: 17, 15: 14, 22: 18, 1: 20},
    )
    jump(1229, 1233)
    jump(1231, 1394)
    # Swap f4/f6 with f8/f10 for top and right conversions.
    seq(
        1237,
        [1236, 1237, 1238, 1239, 1240, 1241, 1242, 1243, 1245, 1253, 1246],
        {9: 19, 19: 21, 11: 10},
    )
    for i in [1237, 1238]:
        w[i] ^= 12 << 16
    for i in [1240, 1243]:
        w[i] ^= (12 << 11) | (12 << 6)
    for i in [1244, 1247]:
        w[i] ^= 12 << 11
    # Distribute (right-15)*4, retaining both shifts.
    regs(1248, 1248, {9: 19, 14: 19})
    imm(1248, -15)
    regs(1249, 1247, {9: 19})
    regs(1250, 1250, {19: 21})
    regs(1251, 1281, {19: 21, 10: 25})
    regs(1252, 1286, {7: 19, 24: 14})
    put(1253, 1249)
    jump(1253, 1256)
    regs(1254, 1286, {7: 21, 24: 25})
    regs(1255, 1252, {1: 22})
    jump(1255, 1259)
    seq(
        1256,
        [
            1254,
            1255,
            1256,
            1257,
            1258,
            1265,
            1260,
            1259,
            1262,
            1263,
            1264,
            1266,
            1267,
            1268,
            1269,
            1270,
        ],
        {17: 9, 20: 31, 11: 10},
    )
    regs(1271, 1270, {3: 2})
    jump(1257, 1281)
    jump(1262, 1267)
    jump(1265, 1271)
    jump(1268, 1281)
    jump(1271, 1278)
    seq(1272, [1277, 1272, 1273, 1274, 1275, 1276, 1271, 1278, 1279], {17: 9, 11: 10})
    jump(1276, 1281)

    seq(
        1281,
        [
            1280,
            1244,
            1288,
            1283,
            1287,
            1285,
            1294,
            1282,
            1284,
            1289,
            1290,
            1291,
            1292,
            1293,
            1286,
        ],
        {4: 5, 25: 15, 18: 17, 15: 14, 14: 24, 31: 13, 12: 11, 10: 21, 24: 15, 13: 12},
    )
    put(1290, 1289)
    jump(1284, 1393)
    regs(1294, 1293, {13: 12, 14: 24})
    regs(1292, 1291, {31: 13, 24: 14})
    regs(1293, 1292, {31: 13, 24: 14})
    # Same clipped rectangle with shifted base and cyclic scratch registers.
    rr = {
        25: 24,
        14: 15,
        24: 14,
        15: 25,
        12: 11,
        13: 12,
        9: 19,
        10: 21,
        17: 9,
        11: 10,
        31: 13,
        20: 31,
        18: 17,
    }
    seq(1296, range(1295, 1396), rr)
    seq(1384, range(1383, 1390), {**rr, 15: 25, 25: 24, 24: 14})
    seq(1391, range(1390, 1396), {5: 6, 20: 31})
    jump(1395, 1224)
    # Score panel. Keep the running score offset in s4 across the loop.
    seq(1397, range(1396, 1413), {14: 15, 15: 25, 25: 24, 24: 14, 18: 17})
    for i in [1401, 1405, 1410]:
        jump(i, 1513)
    seq(1414, [1416, 1414, 1415], {14: 15, 25: 24})
    span(1417, 1448, {17: 18, 18: 17, 15: 25, 24: 14, 25: 24})
    for i in [1432, 1447]:
        flip(i)
    regs(1442, 1442, {4: 19})
    w[1444] ^= (4 ^ 19) << 21
    span(1448, 1464, {14: 25, 25: 14, 15: 14, 18: 17, 19: 18, 17: 19})
    span(1464, 1505, {15: 25, 25: 24, 24: 14, 14: 15, 17: 19, 18: 17, 19: 18})
    flip(1497)
    span(1505, 1512, {25: 24, 18: 17})
    for i in (1401, 1405, 1410):
        jump(i, 1512)
    seq(1512, range(1513, 1524), {24: 2})
    jump(1515, 1969)
    jump(1521, 1969)
    seq(
        1523,
        [
            1525,
            1524,
            1526,
            1528,
            1527,
            1529,
            1531,
            1530,
            1532,
            1536,
            1535,
            1534,
            1533,
            1557,
        ],
        {},
    )
    span(1537, 1551, {22: 19, 19: 20})
    for i in (1547, 1550):
        imm(i, 0xF8)
    seq(1553, [1562, 1555, 1556, 1558, 1559, 1560, 1553, 1554], {4: 17})
    jump(1555, 1559)
    jump(1557, 1561)
    regs(1562, 1622, {4: 4, 15: 17})
    span(1607, 1614, {2: 4})
    seq(1614, [1617, 1614, 1615, 1616, 1619, 1618], {20: 22})
    jump(1619, 1967)
    jump(1625, 1961)
    seq(1626, [1628, 1629, 1631, 1632, 1633, 1634, 1635], {15: 25, 25: 24, 24: 14})
    seq(1633, [1627, 1626, 1638, 1636, 1639, 1643, 1642, 1644, 1652], {25: 15, 0: 0})
    regs(1638, 1643, {2: 3})
    regs(1639, 1642, {})
    regs(1641, 1652, {2: 4})
    # Reassociate the three integer additions used to compute the radar centre.
    regs(1642, 1630, {25: 24, 24: 25})
    regs(1643, 1645, {25: 15})
    seq(1644, [1646, 1649, 1637, 1640, 1641], {15: 25})
    seq(1649, [1648, 1647, 1650, 1651], {25: 14, 14: 15, 2: 3})
    seq(1653, [1653, 1654, 1656, 1655, 1657, 1658, 1660], {15: 25, 2: 4})
    regs(1660, 1659, {14: 6})
    regs(1661, 1664, {3: 7})
    imm(1661, 0xF8)
    put(1662, 1663)
    regs(1663, 1669, {5: 14, 14: 6})
    regs(1664, 1670, {25: 8, 22: 19, 5: 14})
    regs(1665, 1681, {14: 9, 5: 14})
    regs(1666, 1662, {11: 10, 14: 8})
    regs(1667, 1662, {11: 13, 14: 9})
    regs(1668, 1671, {3: 7})
    seq(1669, [1666, 1667, 1674], {25: 24, 24: 25, 3: 7})
    regs(1672, 1672, {6: 14, 25: 10})
    flip(1672)
    regs(1673, 1673, {24: 15, 6: 14})
    regs(1674, 1668, {12: 11, 24: 25, 25: 24})
    regs(1675, 1675, {24: 15, 15: 24})
    regs(1676, 1661, {8: 12})
    regs(1677, 1676, {15: 24})
    jump(1677, 1683)
    put(1678, 1665)
    # Repeat the clipped X end expression on the positive path.
    regs(1679, 1672, {6: 4, 25: 8, 15: 7})
    flip(1679)
    regs(1680, 1673, {24: 25, 6: 4})
    put(1681, 1678)
    jump(1681, 1684)
    regs(1682, 1675, {15: 4, 24: 25})
    put(1683, 1680)
    regs(1684, 1682, {6: 2, 14: 9, 3: 7})
    flip(1684)
    seq(
        1685,
        [1683, 1684, 1685, 1686, 1687, 1688, 1689, 1690, 1691, 1694],
        {6: 2, 25: 15, 15: 25},
    )
    jump(1687, 1691)
    jump(1689, 1692)
    seq(
        1695,
        [1696, 1697, 1695, 1700, 1699, 1698, 1701, 1702, 1703],
        {14: 15, 15: 25, 8: 12},
    )
    regs(1695, 1696, {5: 10, 25: 5})
    regs(1696, 1697, {25: 5, 14: 15})
    regs(1697, 1695, {15: 25})
    regs(1698, 1700, {15: 25, 8: 12})
    seq(1704, range(1705, 1717), {7: 13, 24: 14, 14: 15, 15: 24, 8: 12})
    seq(1716, range(1717, 1748), {9: 7, 15: 24, 14: 15, 7: 13})
    put(1747, 1677)
    seq(1748, range(1749, 1780), {24: 14, 15: 24, 14: 15, 9: 7})
    seq(1779, range(1780, 1785), {4: 2, 12: 11})
    seq(1784, [1785, 1786, 1788, 1789, 1787], {2: 4, 14: 15})
    seq(1789, [1790, 1791, 1793, 1792, 1795, 1796, 1794, 1748], {2: 5, 15: 14})
    jump(1798, 1813)
    put(1799, 1815)
    span(1800, 1806, {20: 22, 14: 15})
    jump(1808, 1813)
    put(1809, 1815)
    regs(1810, 1810, {15: 24})
    regs(1811, 1811, {15: 24})
    w[1811] ^= 16 << 26
    jump(1811, 1957)
    put(1812, 1815)

    seq(
        1813,
        [
            1816,
            1818,
            1819,
            1825,
            1813,
            1814,
            1820,
            1817,
            1821,
            1823,
            1824,
            1830,
            1822,
            1832,
            1826,
            1831,
            1856,
        ],
        {24: 14, 22: 19, 14: 15},
    )

    def fp(i, j, m, swap=False):
        put(i, j)
        assert a[j] >> 26 == 17 and a[j] >> 21 & 31 >= 16
        for s in (6, 11, 16):
            r = a[j] >> s & 31
            if r in m:
                w[i] ^= (r ^ m[r]) << s
        if swap:
            q = (w[i] >> 11 ^ w[i] >> 16) & 31
            w[i] ^= (q << 11) | (q << 16)

    fp(1830, 1827, {0: 12})
    put(1831, 1828)
    jump(1831, 1838)
    fp(1832, 1829, {2: 14})
    seq(1833, [1833, 1834, 1836, 1835, 1854], {14: 15})
    jump(1836, 1857)
    seq(1838, [1837, 1838, 1839, 1840, 1841, 1842], {15: 24, 20: 22, 14: 15})
    jump(1842, 1853)
    seq(1844, [1843, 1844, 1846, 1845, 1848, 1850, 1847, 1849, 1854], {24: 14})
    jump(1851, 1857)
    seq(1853, [1851, 1852, 1853, 1854, 1860, 1858], {14: 15, 15: 24})
    # Pipeline x and z conversions independently.
    fp(1859, 1857, {16: 0})
    put(1860, 1864)
    fp(1861, 1862, {18: 2})
    put(1862, 1869)
    fp(1863, 1859, {16: 0})
    regs(1864, 1855, {5: 7})
    put(1865, 1883)
    fp(1866, 1866, {4: 16, 18: 2})
    put(1867, 1861)
    put(1868, 1919)
    put(1869, 1923)
    put(1870, 1863)
    regs(1871, 1868, {24: 15})
    w[1871] ^= (4 ^ 16) << 11
    put(1872, 1865)
    regs(1873, 1870, {24: 15})
    w[1873] ^= (6 ^ 18) << 11
    put(1874, 1874)
    fp(1875, 1872, {8: 4, 6: 18})
    fp(1876, 1867, {2: 14}, True)
    fp(1877, 1877, {8: 4, 0: 12, 10: 6}, True)
    put(1878, 1871)
    fp(1879, 1879, {16: 8, 10: 6})
    regs(1880, 1873, {10: 6})
    put(1881, 1881)
    regs(1882, 1875, {10: 6, 19: 20})
    regs(1883, 1880, {8: 5})
    w[1883] ^= (16 ^ 8) << 11
    seq(1884, [1876, 1878, 1882, 1886, 1884, 1885], {14: 24, 15: 14, 8: 5, 19: 20})
    jump(1886, 1890)
    jump(1888, 1890)
    seq(1890, range(1887, 1906), {24: 14, 14: 15, 15: 24, 10: 6, 19: 20, 5: 7})
    regs(1902, 1899, {24: 14, 15: 24})
    seq(1909, range(1906, 1919), {8: 5, 19: 20, 7: 9, 24: 14, 15: 24, 14: 15, 5: 7})
    regs(1922, 1920, {24: 14})
    put(1923, 1922)
    regs(1924, 1921, {24: 14})
    seq(1925, range(1924, 1960), {14: 15, 15: 24, 24: 14, 7: 9})
    jump(1959, 1798)
    seq(1961, range(1960, 1968), {14: 2})
    jump(1965, 1621)
    regs(1969, 1969, {14: 2})
    w[1969] ^= 16 << 26
    jump(1969, 1981)
    put(1970, 1968)

    for i in range(1067, 1995):
        labels[i] = order[i] if order[i] not in labels[:i] else 3000 + i
    tables = {
        547: {
            549,
            551,
            553,
            555,
            557,
            559,
            561,
            563,
            565,
            567,
            569,
            571,
            578,
            580,
            583,
            587,
        },
        948: {950, 952, 954, 956, 959, 965},
    }
    a, b = src, w

    def branch(v):
        return v >> 26 in (1, 4, 5, 6, 7, 20, 21, 22, 23) or v >> 21 == 0x228

    def dest(i, v):
        return i + 1 + ((v & 65535) ^ 32768) - 32768

    assert len(set(labels)) == 1995

    def flow(code, labels):
        visited = set()
        edges = defaultdict(set)
        seen = {}
        q = deque()

        def push(i, state):
            if i in seen:
                old = seen[i]
                change = False
                for r, s in state.items():
                    if not s <= old[r]:
                        old[r] |= s
                        change = True
                if not change:
                    return
            else:
                seen[i] = state.copy()
            q.append(i)

        push(0, {i: frozenset([-1 - i]) for i in range(68)})

        def one(i, state):
            visited.add(i)
            v = code[i]
            op = v >> 26
            s = v >> 21 & 31
            t = v >> 16 & 31
            z = v >> 11 & 31
            fd = v >> 6 & 31
            f = v & 63
            k = labels[i]

            def take(regs):
                for j, r in enumerate(regs):
                    edges[k, j] |= state[r]

            def calc(out, *regs):
                take(regs)
                if out:
                    state[out] = frozenset([k])

            if not v:
                return
            if op == 0:
                if f in (4, 7):
                    calc(z, s, t)
                elif f in (0, 3):
                    calc(z, t)
                elif f in (25, 26):
                    calc(65, s, t)
                    state[66] = state[65]
                elif f in (16, 18):
                    calc(z, 65 if f == 16 else 66)
                elif f == 37 and t == 0:
                    calc(z, s)
                elif f in (33, 35, 36, 37, 42):
                    calc(z, s, t)
                elif f == 8:
                    take([s])
                elif f != 13:
                    raise ValueError(i, v)
            elif op in (9, 10, 11, 12, 13, 14, 15, 32, 33, 35, 36, 37):
                calc(t, s)
            elif op in (40, 41, 43):
                take([s, t])
            elif op == 53:
                calc(t + 32, s)
                state[t + 33] = state[t + 32]
            elif op == 61:
                take([s, t + 32, t + 33])
            elif op == 49:
                calc(t + 32, s)
            elif op == 57:
                take([s, t + 32])
            elif op == 17:
                if s == 8:
                    take([64])
                elif s == 0:
                    calc(t, z + 32)
                elif s == 4:
                    calc(z + 32, t)
                elif f >= 48:
                    calc(64, z + 32, t + 32)
                elif f in (4, 5, 6, 7, 13, 32):
                    calc(fd + 32, z + 32)
                elif f in (0, 1, 2, 3):
                    calc(fd + 32, z + 32, t + 32)
                else:
                    raise ValueError(i, v)
            elif op in (4, 5, 20, 21):
                take([s, t])
            elif op in (1, 6, 7, 22, 23):
                take([s])
            elif op == 3:
                state[31] = frozenset([k])
            else:
                raise ValueError(i, v)

        while q:
            i = q.popleft()
            state = seen[i].copy()
            v = code[i]
            op = v >> 26
            k = labels[i]
            one(i, state)
            if branch(v):
                likely = (
                    op in (20, 21, 22, 23)
                    or (op == 1 and v & 0x20000)
                    or (op == 17 and v & 0x20000)
                )
                if likely:
                    push(i + 2, state)
                one(i + 1, state)
                push(dest(i, v), state)
                if not likely and v >> 16 != 0x1000:
                    push(i + 2, state)
            elif op == 3:
                one(i + 1, state)
                count = {
                    0x4332C: 4,
                    0x10D0EC: 4,
                    0x859AC: 2,
                    0x42D94: 4,
                    0x91534: 3,
                    0x916B4: 4,
                    0x93B58: 4,
                }[int(refs[4 * i][0][1].split("_")[-1], 16) & 0xFFFFFF]
                regs = range(4, 4 + count)
                for j, r in enumerate(regs):
                    edges[k, j] |= state[r]
                for r in [*range(1, 16), 24, 25, *range(32, 52), 64, 65, 66]:
                    state[r] = frozenset([k * 100 + r + 2000])
                push(i + 2, state)
            elif i in tables:
                assert v & 63 == 8
                one(i + 1, state)
                for target in tables[i]:
                    push(target, state)
            elif v == 0x03E00008:
                one(i + 1, state)
                for r in (2, *range(16, 24), 29, 30, 31, 52, 53):
                    edges[k, r + 80] |= state[r]
            elif not (op == 0 and v & 63 == 13):
                push(i + 1, state)

        assert set(range(len(code))) - visited == (
            {914, 1269} if code is a else {904, 914, 1270}
        )
        return edges

    orig = flow(a, list(range(len(a))))
    new = flow(b, labels)
    for i in [506, 515]:
        orig[i, 0], orig[i, 1] = orig[i, 1], orig[i, 0]

    # Loop carried flag byte and player limit. The old likely branch loaded
    # the next byte in the delay slot. New branch instead delays the increment.
    assert orig.pop((1066, 0)) == {1063}
    assert orig[861, 0] == {859} and orig[864, 0] == {861, 1066}
    orig[861, 0].add(1063)
    orig[864, 0].remove(1066)
    assert orig[1064, 0] == {1061}
    assert (b[851] & 65535) == (b[1061] & 65535) == 0
    # Inactive player skips the second limit read without intervening calls.
    orig[1064, 0].add(851)
    # Flags copy and unused masked type.
    assert orig.pop((901, 0)) == {898} and orig.pop((943, 0)) == {939}
    for i in [904, 906, 910]:
        assert orig[i, 0] == {901}
        orig[i, 0] = {898}
    # Player byte base is now folded directly into one store and sunk in the other path.
    assert (
        a[860] == a[982]
        and (a[860] & 65535) == (b[922] & 65535) == (b[963] & 65535) == 0x210
    )
    assert orig.pop((982, 0)) == {0}
    assert orig[933, 0] == orig[927, 0] == orig[960, 0] == {860, 982}
    assert orig[933, 1] == orig[927, 1] == orig[960, 1] == {855, 1062}
    del orig[933, 0], orig[933, 1]
    assert orig[936, 0] == {933}
    orig[936, 0] = {927}
    orig[927, 0], orig[927, 1] = orig[927, 1], {860}
    orig[960, 0] = {0}
    # Extra row spill, restored before the row calculation.
    assert new.pop((3974, 0)) == new.pop((3981, 0)) == {0}
    assert new.pop((3974, 1)) == orig[1007, 1] == {895, 965}
    assert b[974] & 65535 == b[981] & 65535 == 0x168
    new[1007, 1].remove(3981)
    # Incoming shift reaches only the dead spill. Verify every flag byte
    # through the actual branch and delay-slot instructions up to the shift.
    assert new.pop((3860, 0)) == new.pop((4066, 0)) == {0}
    assert new.pop((4066, 1)) == {897, 913, 918, 3860}

    def run(w, n):
        r = {0: 0, **({18: -1, 21: 3, 17: n} if w is b else {22: -1, 20: 3, 3: n})}

        def step(v):
            op = v >> 26
            s = v >> 21 & 31
            t = v >> 16 & 31
            k = (v & 65535) - ((v & 32768) << 1)
            if not v:
                return
            if op == 9:
                r[t] = r[s] + k
            elif op == 12:
                r[t] = r[s] & k
            elif op == 0 and v & 63 == 37:
                r[v >> 11 & 31] = r[s] | r[t]
            else:
                raise AssertionError(hex(v))

        i = 898 if w is b else 899
        if w is a:
            step(w[897])
        while i < 919:
            v = w[i]
            op = v >> 26
            if op in (4, 20):
                take = r[v >> 21 & 31] == r[v >> 16 & 31]
                if take or op == 4:
                    step(w[i + 1])
                i = dest(i, v) if take else i + 2
            else:
                step(v)
                i += 1
        icon = r[18 if w is b else 22]
        return icon, r[22 if w is b else 18] if icon >= 0 and icon != 3 else None

    for n in range(256):
        assert run(a, n) == run(b, n)
    for k in [(924, 0), (928, 0), (932, 1)]:
        assert orig[k] == {897, 913, 918}
        new[k].remove(3860)

    # barMode may be reloaded after writing the four non-stack Gfx slots.
    assert b[1067] == b[1097] and new.pop((4097, 0)) == {0}
    assert new[1098, 0] == {4097}
    new[1098, 0] = {1067}
    assert orig.pop((1106, 0)) == {1068} and orig.pop((1106, 1)) == {1105}
    assert a[1068] == 0x0000B825
    for i in [1112, 1137, 1150]:
        assert orig[i, 0] == {1106, 1150}
        orig[i, 0] = {1105, 1150}
    # x*4-60 == (x-15)*4 in 32-bit modular arithmetic.
    assert a[1248] & 65535 == (-60 & 65535) and b[1248] & 65535 == (-15 & 65535)
    assert a[1247] & 2047 == b[1249] & 2047 == 128
    assert orig[1247, 0] == {1243} and orig[1248, 0] == {1247}
    orig[1248, 0], orig[1247, 0] = {1243}, {1248}
    assert orig.pop((1261, 0)) == {1257} and orig[1270, 0] == {1261}
    orig[1270, 0] = {1257}
    # Additional copies for left edge, top and signed y.
    for k, srcid in [(4254, 1281), (4295, 1284), (1286, 1247)]:
        assert new.pop((k, 0)) == {srcid}
    for i in [1299, 1321, 1385]:
        assert orig[i, int(i == 1299)] == {1248, 1385}
        orig[i, int(i == 1299)] = {1286, 1385}
    for i, j in [(1282, 0), (1311, 1), (1351, 0)]:
        assert orig[i, j] == {1281}
        orig[i, j] = {4254}
    for i in [1330, 1333, 1354]:
        assert orig[i, 0] == {1286}
        orig[i, 0] = {4295}
    assert orig.pop((1286, 0)) == {1284}
    assert orig.pop((1413, 0)) == {0} and orig.pop((1413, 1)) == {-1}
    assert not any(
        v >> 26 == 35 and v >> 21 & 31 == 29 and v & 65535 == 0x64 for v in b
    )
    for i in [1432, 1447, 1497]:
        assert a[i] & 63 == b[i] & 63 == 33
        orig[i, 0], orig[i, 1] = orig[i, 1], orig[i, 0]

    # Dead score-row offset, then a copy of the radar texture address.
    assert orig.pop((1512, 0)) == {0} and orig.pop((1512, 1)) == {1511}
    assert new.pop((4622, 0)) == orig[1622, 0] == {1621}
    assert new[1622, 0] == orig[1561, 0] == {1554, 1560}
    new[1561, 0] = new.pop((1622, 0))
    new[1622, 0] = {1621}
    assert new[1623, 0] == {4622}
    new[1623, 0] = {1622}
    # Reassociate only unsigned machine-word adds.
    assert all(
        x[i] & 63 == 33
        for x, ids in [(a, [1630, 1645]), (b, [1642, 1643])]
        for i in ids
    )
    for k, old, val in [
        ((1630, 0), 1626, 1627),
        ((1630, 1), 1627, 1642),
        ((1645, 1), 1642, 1626),
    ]:
        assert orig[k] == {old}
        orig[k] = {val}
    # Both clipped endpoints share the scaled inset. The repeated top-left
    # calculation in IDO is replaced by copies and the end is recomputed.
    assert orig.pop((1692, 0)) == {1662} and orig[1662, 0] == {1659}
    assert orig.pop((1693, 0)) == orig[1670, 0] == {1540}
    assert orig.pop((1704, 0)) == orig[1681, 0] == {1649}
    assert orig.pop((1693, 1)) == orig.pop((1704, 1)) == {1692}
    assert orig[1670, 1] == orig[1681, 1] == {1669}
    assert orig[1669, 0] == {1659} and a[1669] & 2047 == a[1692] & 2047
    orig[1662, 0] = {1670}
    assert new.pop((4667, 0)) == {1681}
    assert orig[1696, 0] == {1693}
    orig[1696, 0] = {1662}
    for k in (1705, 1747):
        assert orig[k, 0] == {1704}
        orig[k, 0] = {4667}
    assert orig[1672, 0] == {1670} and orig[1672, 1] == {1671}
    orig[1672, 0], orig[1672, 1] = {1671}, {1662}
    assert new.pop((4679, 0)) == {1674} and new.pop((4679, 1)) == {1670}
    assert new[1674, 0] == {1671}
    assert new.pop((4680, 0)) == {4679} and new.pop((4682, 0)) == {4680}
    assert orig.pop((1679, 0)) == {1675} and orig[1686, 0] == {1679, 1680}
    orig[1686, 0] = {4682, 1680}
    # Same integer sum and the two marker floating sums have reversed inputs.
    for i in (1682, 1867, 1877):
        orig[i, 0], orig[i, 1] = orig[i, 1], orig[i, 0]
    # The skip on an invisible actor goes to the common increment.
    assert a[1812] == a[1956] == b[1957]
    assert orig.pop((1812, 0)) == {1677, 1812, 1956}
    for i in (1798, 1801, 1803, 1828, 1840, 1956, 1958):
        orig[i, 0].remove(1812)
    assert orig.pop((1799, 0)) == orig.pop((1809, 0)) == orig[1813, 0] == {1649}
    assert orig[1817, 0] == {1799, 1809, 1813}
    orig[1817, 0] = {1813}
    for k in [4809, 4812]:
        assert new.pop((k, 0)) == new[1815, 0] == {1794, 1955}
    for k in [1818, 1819]:
        assert new[k, 0] == {1815, 4809, 4812}
        new[k, 0] = {1815}
    for k in [4852, 4856]:
        assert new.pop((k, 0)) == new[1854, 0] == {1797, 1959}
    assert new[1857, 0] == {1854, 4852, 4856}
    new[1857, 0] = {1854}
    # With radar disabled there is no intervening helper that can mutate the flag.
    assert b[1513] == b[1968] and new[1969, 0] == {1514, 1967}
    new[1969, 0].remove(1514)
    assert a[1970] == a[1981] and orig.pop((1970, 0)) <= orig[1981, 0]
    orig[1993, 82].remove(1970)

    assert orig == new

    def rel(i):
        r = refs.get(4 * i, [])
        assert len(r) <= 1
        return ":".join(r[0]) if r else "-"

    count = 0
    for i, (v, u) in enumerate(zip(src, w)):
        j = order[i]
        if v == u and rel(i) == rel(j):
            continue
        why = (
            "Normalize HUD coordinate and icon command scheduling and register allocation",
            "Restore status bar register allocation and switch and division scheduling",
            "Restore bar display pointers and grenade and score loop allocation",
            "Restore radar command scheduling and marker register allocation",
        )[int(i >= 845) + int(i >= 1067) + int(i >= 1512)]
        yield f"game_BC510,func_150918EC,{hex(4*i)},0x{v:08X},0x{u:08X},{rel(i)},{rel(j)},{why},,,false"
        count += 1
    assert count == 1081


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments.game_paired_ground_constructor_match import payload

    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    for line in rows(*payload(Path(sys.argv[1]), "func_150918EC")):
        print(line)
