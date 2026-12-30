"""Reproduce and check IDO scheduling for the type-2 actor command provider.

Inputs are the compact C object and a project ELF for symbol addresses and
read-only table validation. No instructions are imported from the retail image.
The verifier compares values at calls, memory operations, control transfers
and returns on both sides, including branch-likely annulment. Assumes ordinary
nonvolatile game memory, disjoint actor/stack/command storage, and the retail
masked FP environment. It does not model traps due to invalid pointers.
"""

from pathlib import Path
from collections import Counter, deque
import hashlib
import re
import struct
import subprocess as sp
import sys

# Entry indices in the expanded function, in selector order.
TARGETS = [
    [
        23,
        46,
        51,
        57,
        75,
        67,
        39,
        80,
        104,
        62,
        666,
        115,
        115,
        124,
        133,
        142,
        189,
        231,
        272,
        275,
        669,
        678,
        687,
        709,
        712,
        732,
        735,
        750,
        807,
        771,
        782,
        794,
        822,
        828,
        856,
        886,
        879,
        916,
        923,
        955,
        959,
        962,
        969,
        976,
        996,
        999,
        1017,
        1077,
        1080,
        1083,
        1086,
        1098,
        1214,
        1241,
        1257,
        1260,
        1263,
        1266,
        1281,
        1295,
        1305,
        1327,
        1333,
        1336,
        1350,
        1356,
        1362,
        1395,
        1443,
        1447,
        1454,
        1458,
        1466,
        1469,
        1474,
        1482,
        1487,
        1497,
        1527,
        1530,
        1538,
        2140,
        819,
        1542,
        1566,
        1014,
        1560,
        1563,
        1600,
        789,
        636,
        646,
        656,
        2140,
        581,
        592,
        304,
        366,
        428,
        490,
        540,
        329,
        334,
        1605,
        1608,
        1638,
        1649,
        1615,
        1630,
        1664,
        1671,
        939,
        1677,
        700,
        1750,
        1753,
        1757,
        1771,
        1777,
        1786,
        1894,
        1904,
        1944,
        1948,
        1951,
        1955,
        1959,
        1963,
        1977,
        1980,
        1990,
        1993,
        1997,
        2016,
        2019,
        2024,
        2029,
        2032,
        2047,
        2043,
        2089,
        2132,
    ],
    [1795, 1834, 1838, 1844, 1869, 1883],
]

# o32 argument counts, with leading floats handled separately at calls.
ARGC = {
    0x1505EEF4: 1,
    0x1504BAF0: 1,
    0x15086D48: 1,
    0x15086CBC: 4,
    0x1507BB28: 2,
    0x150432CC: 2,
    0x15042D78: 1,
    0x150432FC: 2,
    0x15085710: 3,
    0x150859AC: 2,
    0x1518BA90: 3,
    0x1518BBF4: 1,
    0x15084000: 1,
    0x15085410: 2,
    0x15172D28: 2,
    0x1507EB2C: 1,
    0x1507EB4C: 2,
    0x15080620: 4,
    0x1505D024: 4,
    0x1505D1C4: 8,
    0x15072208: 2,
    0x15062BDC: 3,
    0x1505E650: 7,
    0x15047D60: 1,
    0x15047C00: 1,
    0x150ADA20: 0,
    0x1510E7A4: 14,
    0x1503DE70: 3,
    0x15083568: 4,
    0x150836CC: 2,
    0x1503195C: 3,
    0x15083E90: 1,
    0x1506160C: 5,
    0x15063404: 1,
    0x15063570: 1,
    0x150634E4: 1,
    0x15048AD0: 2,
    0x1514DE94: 1,
    0x15052F9C: 10,
    0x15193660: 3,
    0x151937F4: 3,
    0x151D6BFC: 3,
    0x1505959C: 2,
    0x15063254: 4,
    0x1507D1D8: 1,
    0x1507D4F8: 1,
    0x1507CD64: 2,
    0x1517EE40: 6,
    0x15060F28: 2,
}

# Each cycle moves the next instruction into the current slot. The last
# receives the first. Indices include the two inserted pipeline slots.
CYCLES = [
    [324, 325, 326, 328],
    [340, 346, 342, 347, 345],
    [1203, 1204, 1206, 1205, 1207, 1208, 1209, 1210, 1211, 1213],
    [1266, 1267, 1268, 1269],
    [1270, 1271],
    [1476, 1477],
    [1482, 1484],
    [1487, 1488, 1490],
    [1664, 1665],
    [1666, 1668, 1670, 1673, 1674, 1676],
    [1743, 1744, 1745, 1746, 1747, 1749],
    [1797, 1798],
]

# (field shift, original register, retail register, destination indices).
REGISTERS = [
    [6, 2, 0, [1179]],
    [6, 4, 8, [1209, 1353, 1434]],
    [6, 6, 10, [1690, 1736, 1746]],
    [6, 8, 6, [1210, 1409, 1463, 1692, 1745]],
    [6, 10, 16, [1734]],
    [6, 12, 2, [1184]],
    [6, 16, 18, [1273, 1421, 1689, 1719, 1737, 1969]],
    [6, 18, 0, [1971]],
    [6, 18, 4, [1691, 1744]],
    [11, 2, 4, [1682]],
    [11, 3, 2, [1686]],
    [11, 4, 8, [1210, 1438, 1688, 1690, 1731, 1733, 1743, 1745]],
    [11, 5, 3, [1681]],
    [11, 6, 3, [830, 858]],
    [11, 6, 8, [1176, 1179]],
    [11, 6, 10, [1409, 1461, 1463, 1692, 1737]],
    [11, 8, 4, [2133, 2135]],
    [11, 8, 6, [1414, 1694, 1732, 1734]],
    [11, 8, 10, [1177, 1184]],
    [11, 10, 14, [1724]],
    [11, 10, 16, [1271, 1273, 1421, 1687, 1689, 1716, 1719, 1966, 1969]],
    [11, 11, 12, [1673]],
    [11, 11, 24, [1714, 1767, 1808]],
    [11, 12, 15, [2102]],
    [11, 13, 25, [1718, 1768]],
    [11, 14, 15, [1703, 1804]],
    [11, 15, 10, [2097]],
    [11, 15, 13, [1702]],
    [11, 16, 18, [1274, 1426, 1691, 1723, 1971]],
    [11, 18, 0, [1972]],
    [11, 18, 4, [1207, 1209, 1351, 1353, 1434, 1693, 1746]],
    [11, 24, 10, [1762]],
    [11, 24, 15, [1666]],
    [11, 25, 12, [1789]],
    [11, 25, 15, [1847]],
    [16, 0, 6, [1178, 1195, 1196, 1197]],
    [16, 1, 3, [736, 1023, 1026, 1306, 1650]],
    [16, 1, 5, [1314]],
    [16, 1, 10, [1651]],
    [16, 1, 15, [737]],
    [16, 2, 0, [1185, 1186, 1201, 1203]],
    [16, 2, 4, [337, 338, 1683, 1685]],
    [16, 3, 2, [1678, 1679, 1681, 1688]],
    [16, 3, 4, [1022]],
    [16, 3, 5, [900, 902]],
    [16, 3, 6, [838, 841, 843, 865, 868, 870]],
    [16, 4, 8, [1355, 1965, 1971]],
    [16, 5, 3, [1682]],
    [16, 6, 3, [839, 866]],
    [16, 6, 10, [1205, 1210, 1404, 1747]],
    [16, 8, 3, [897, 899]],
    [16, 8, 6, [1211, 1465, 1746]],
    [16, 8, 10, [1898, 1900]],
    [16, 8, 13, [1839, 1841]],
    [16, 8, 24, [1853, 1855]],
    [16, 10, 4, [1665]],
    [16, 10, 13, [1894]],
    [16, 10, 14, [1725, 1757, 1774, 1776, 1821, 1825]],
    [16, 10, 16, [1181, 1198, 1418, 1737]],
    [16, 10, 24, [2101]],
    [16, 11, 14, [1854, 1861]],
    [16, 11, 24, [1715, 1753, 1756, 1768]],
    [16, 12, 2, [1190, 1191, 1202, 1206]],
    [16, 12, 3, [1664, 1666]],
    [16, 12, 11, [1699, 1701, 1712, 1716, 1760, 1777, 1780, 1822]],
    [16, 13, 3, [1724]],
    [16, 13, 11, [1856, 1857]],
    [16, 13, 25, [1754, 1770, 1806, 1807, 1819]],
    [16, 14, 3, [1671, 1673]],
    [16, 14, 15, [1707, 1741, 1743, 1766]],
    [16, 14, 25, [1852]],
    [16, 15, 10, [1667, 1668, 1838]],
    [16, 15, 13, [1728, 1731, 1761, 1762, 1781, 1782]],
    [16, 16, 18, [1183, 1200, 1738]],
    [16, 18, 4, [1431, 1717, 1723]],
    [16, 24, 10, [1700, 1703, 1729, 1732, 1764, 1783, 1785]],
    [16, 24, 12, [1840, 1843, 2103]],
    [16, 25, 4, [1672, 1674]],
    [16, 25, 12, [1711, 1750, 1752, 1759, 1765, 1786, 1789, 1791, 1792]],
    [21, 2, 4, [338, 341, 344, 1686]],
    [21, 3, 2, [1682]],
    [21, 3, 4, [1024, 1026, 1028]],
    [21, 3, 5, [908]],
    [21, 3, 25, [1724]],
    [21, 5, 3, [1314, 1683]],
    [21, 6, 3, [839, 842, 851, 866, 874]],
    [21, 8, 3, [902]],
    [21, 10, 3, [1651]],
    [21, 10, 4, [1667]],
    [21, 10, 12, [2113]],
    [21, 10, 13, [1895]],
    [21, 10, 14, [1758]],
    [21, 11, 12, [1674]],
    [21, 11, 24, [1720, 1819]],
    [21, 12, 11, [1704, 1762, 1825]],
    [21, 12, 15, [2103]],
    [21, 13, 25, [1756, 1807]],
    [21, 14, 15, [1768, 1805, 1816]],
    [21, 14, 25, [1855]],
    [21, 15, 3, [737]],
    [21, 15, 10, [1841, 2100, 2110]],
    [21, 15, 13, [1703]],
    [21, 17, 2, [317, 322, 325, 1666, 1673]],
    [21, 24, 15, [1668]],
    [21, 25, 12, [1714, 1767, 1787, 1793]],
    [21, 25, 15, [1849]],
]

# Compact text, relocations, verified result and branch-adjusted input.
HASHES = [
    "a202e332a81e490d86b63d9af6d1dcc8b112433e7092311b7009a2cb80cb1a95",
    "15a10e4bf7c613521bb6423d6bbc561877b9edce2f30eb6bc275aa9a87fe3c4e",
    "3b7956ff703fb15e5a07da70847915489b02e2f7539a36fffe05e98274d45948",
    "bc1e08e0b344c9597bca90ef8301244489b67ce26bbac03a4793b31ac05bd25f",
]


def verify(left, right, tables, argc):
    assert len(left) == len(right) == 2146
    assert list(map(len, tables)) == [142, 6]
    seen = [set(), set()]
    calls = set()

    def step(words, start, R, side):
        reads = []
        writes = []

        def data(i):
            seen[side].add(i)
            ins = words[i]
            o = ins >> 26
            s = ins >> 21 & 31
            t = ins >> 16 & 31
            d = ins >> 11 & 31
            f = ins >> 6 & 31
            fn = ins & 63
            u = ins & 65535
            m = u - 65536 * (u >= 32768)
            x, y = R[s], R[t]
            if not ins:
                return
            if o == 0:
                if fn in (0, 3):
                    R[d] = ("shift", fn, y, f)
                elif fn in (16, 18):
                    R[d] = R[64 + (fn == 16)]
                elif fn in (26, 27):
                    R[64], R[65] = ("div", fn, x, y), ("rem", fn, x, y)
                elif fn in (33, 36, 37, 38, 39):
                    R[d] = x if fn == 37 and y == 0 else ("comm", fn, frozenset([x, y]))
                elif fn in (35, 42):
                    R[d] = ("int", fn, x, y)
                else:
                    raise ValueError((i, hex(ins)))
            elif o in (9, 10, 11, 12, 13, 14, 15):
                if o == 15:
                    R[t] = u << 16
                elif o == 9 and isinstance(x, int):
                    R[t] = (x + m) & 0xFFFFFFFF
                elif o == 13 and x == 0:
                    R[t] = u
                else:
                    R[t] = ("imm", o, x, u)
            elif o in (32, 33, 35, 36, 37, 49, 40, 41, 43, 57):
                addr = (x + m) & 0xFFFFFFFF if isinstance(x, int) else ("address", x, m)
                k = t + 32 * (o in (49, 57))
                if o in (40, 41, 43, 57):
                    writes.append((o, addr, R[k]))
                else:
                    # The z store does not alias the sixth argument or local height.
                    epoch = len(writes)
                    if (
                        start == 1201
                        and epoch == 2
                        and (s, m, o) in ((16, 24, 35), (29, 232, 49))
                    ):
                        assert writes[1][:2] == (57, ("address", R[17], 28))
                        epoch = 1
                    v = ("read", epoch, o, addr)
                    reads.append(v)
                    R[k] = v
            elif o == 17:
                if s in (0, 2, 4, 6):
                    assert ins & 2047 == 0
                if s == 0:
                    R[t] = R[32 + d]
                elif s == 4:
                    R[32 + d] = R[t]
                elif s == 2:
                    R[t] = R[66]
                elif s == 6:
                    R[66] = R[t]
                elif (s, fn) in (
                    (16, 13),
                    (16, 36),
                    (20, 32),
                    (16, 7),
                    (16, 0),
                    (16, 1),
                    (16, 2),
                    (16, 60),
                ):
                    if fn in (7, 13, 32, 36):
                        assert t == 0
                    val = (
                        "fp",
                        s,
                        fn,
                        R[32 + d],
                        R[32 + t] if fn in (0, 1, 2, 60) else None,
                    )
                    if fn == 60:
                        R[66] = ("compare", R[66], val)
                    else:
                        R[32 + f] = val
                    if fn in (13, 36):
                        R[66] = ("convert", R[66], val)
                else:
                    raise ValueError((i, hex(ins)))
            else:
                raise ValueError((i, hex(ins)))
            assert R[0] == 0

        pc = start
        for _ in range(len(words)):
            seen[side].add(pc)
            v = words[pc]
            op = v >> 26
            s = v >> 21 & 31
            t = v >> 16 & 31
            if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or (op == 17 and s == 8):
                dest = pc + 1 + (v & 65535) - 65536 * bool(v & 32768)
                if v >> 16 == 0x1000:
                    data(pc + 1)
                    pc = dest
                    continue
                if op in (4, 5, 20, 21):
                    cond = (op, frozenset((R[s], R[t])))
                elif op == 17:
                    cond = (op, t, R[66])
                else:
                    cond = (op, t, R[s])
                before = (pc + 2, R.copy(), writes.copy(), Counter(reads))
                data(pc + 1)
                yes = (dest, R, writes, Counter(reads))
                no = before if op >= 20 else (pc + 2, R, writes, Counter(reads))
                return cond, [yes, no]
            if op == 3:
                addr = (v & 0x3FFFFFF) * 4 | 0x10000000
                calls.add(pc)
                R[31] = ("ra", pc + 2)
                data(pc + 1)
                assert addr in argc
                n = argc[addr]
                args = R[4 : 4 + min(n, 4)]
                if addr in (0x15047D60, 0x15047C00, 0x1505D1C4):
                    args[0] = R[44]
                if addr == 0x1505D1C4:
                    args[1] = R[46]
                act = ("call", pc, addr, args, R[29])
                for j in [*range(1, 16), 24, 25, *range(32, 52), 64, 65, 66]:
                    R[j] = ("result", pc, j)
                return act, [(pc + 2, R, writes, Counter(reads))]
            if op == 0 and v & 63 == 8:
                jump = R[s]
                data(pc + 1)
                if pc in (21, 1793):
                    return ("switch", jump), [
                        (q, R, writes, Counter(reads)) for q in tables[pc != 21]
                    ]
                assert pc == 2144 and s == 31, pc
                return (
                    "return",
                    jump,
                    R[2],
                    R[16:24],
                    R[28:32],
                    R[52:64],
                    writes,
                    Counter(reads),
                ), []
            if op == 0 and v & 63 == 13:
                return ("break", v, writes, Counter(reads)), []
            data(pc)
            pc += 1
        raise ValueError(start)

    # Intersect register equalities at joins until no edge weakens them.
    identity = frozenset((i, i) for i in range(67))
    work = deque([(0, 0, identity, None)])
    known = {}
    steps = 0
    while work:
        a, b, rel, saved = work.popleft()
        if saved is None and (a, b) in known:
            rel = known[a, b] & rel
            if rel == known[a, b]:
                continue
        if saved is None:
            known[a, b] = rel
        steps += 1
        assert steps < 4000
        L = [("l", i) for i in range(67)]
        R = [("r", i) for i in range(67)]
        L[0] = R[0] = 0
        for p, q in sorted(rel):
            if L[p] != R[q]:
                x, y = (R[q], L[p]) if R[q] != 0 else (L[p], R[q])
                L = [y if v == x else v for v in L]
                R = [y if v == x else v for v in R]
        if saved is not None:
            L, R = saved
        act, xx = step(left, a, L, 0)
        alt, yy = step(right, b, R, 1)
        if act != alt:

            def delta(x, y):
                if (
                    isinstance(x, (list, tuple))
                    and type(x) == type(y)
                    and len(x) == len(y)
                ):
                    return next(
                        (k, delta(p, q)) for k, (p, q) in enumerate(zip(x, y)) if p != q
                    )
                if isinstance(x, Counter) and isinstance(y, Counter):
                    return x - y, y - x
                return x, y

            raise ValueError((a, b), delta(act, alt))
        assert len(xx) == len(yy)
        for (i, m, u, h), (j, n, v, k) in zip(xx, yy):
            assert u == v, ((a, b), u, v)
            assert h == k, ((a, b), h - k, k - h)
            index = {}
            for q, x in enumerate(n):
                index.setdefault(x, []).append(q)
            match = frozenset((p, q) for p, x in enumerate(m) for q in index.get(x, []))
            # Preserve the screen-cell arithmetic across the adjacent mode checks.
            work.append(
                (
                    i,
                    j,
                    match,
                    (m.copy(), n.copy()) if 334 <= a < 346 and i <= 346 else None,
                )
            )
    assert len(known) == 491 and steps == 543 and len(calls) == 79
    assert seen[0] == seen[1] and len(seen[0]) == 2126
    # The only changed unreachable word duplicates a live branch-likely load.
    assert {i for i in set(range(2146)) - seen[0] if left[i] != right[i]} == {1765}
    assert left[1765] == left[1759] and right[1765] == right[1759]
    return seen


def digest(x):
    return hashlib.sha256(x).hexdigest()


def align_legacy(raw, refs):
    assert digest(raw) == HASHES[0]
    assert digest(repr(sorted(refs.items())).encode()) == HASHES[1]
    assert len(refs) == 217 and all(len(v) == 1 for v in refs.values())
    src = struct.unpack(">2144I", raw)
    # Account for the two missing COP1 pipeline slots in command 0x3A.
    gaps = (1269, 1272)

    def pos(i):
        return i + int(i >= 1269) + int(i >= 1271)

    origins = [i for i in range(2146) if i not in gaps]
    assert origins == list(map(pos, range(2144)))
    aligned = [0] * 2146
    for i, x in enumerate(src):
        op = x >> 26
        if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or (op == 17 and x >> 21 & 31 == 8):
            target = i + 1 + (x & 65535) - 65536 * bool(x & 32768)
            assert 0 <= target < len(src) and pos(i + 1) == pos(i) + 1
            x = (x & 0xFFFF0000) | ((pos(target) - pos(i) - 1) & 65535)
        aligned[pos(i)] = x
    reloc = {4 * pos(k // 4): v for k, v in refs.items()}
    return src, aligned, reloc, origins


# A case-local speed now emits both COP1 delay instructions in command 0x3A.
# Keep the earlier profile available for reproducing historical evidence.
FULL_HASHES = (
    "896b92f88861cff2de387c66f946d5fca019327fc0986730c3f027dc6c7b4cb0",
    "bbbc3501f4272d3d744a3238101f447f011d07dd4b2b8b3e281a9542930e208e",
    "106e11b039120880452032cbf22b746e79467137e8ea566ae7d6aa9258f1d3a3",
)


def schedule(raw, refs):
    if len(raw) == 2146 * 4:
        assert digest(raw) == FULL_HASHES[0]
        assert digest(repr(sorted(refs.items())).encode()) == FULL_HASHES[1]
        src = struct.unpack(">2146I", raw)
        aligned, reloc, origins = list(src), refs, list(range(2146))
    else:
        src, aligned, reloc, origins = align_legacy(raw, refs)
    final = aligned.copy()
    moved = set()
    for cycle in CYCLES:
        if len(src) == 2146 and cycle[0] in (1266, 1270):
            continue
        for i, j in zip(cycle, cycle[1:] + cycle[:1]):
            assert i not in moved and 4 * i not in reloc
            moved.add(i)
            final[i] = aligned[j]
    for shift, old, new, indices in REGISTERS:
        for i in indices:
            word = final[i]
            op = word >> 26
            assert shift in (21, 16, 11, 6) and (
                op in (17, 49, 57) or (old != 0 and new != 0)
            )
            assert shift >= 16 or op in (0, 17)
            assert shift != 6 or op == 17
            assert word >> shift & 31 == old
            final[i] ^= (old ^ new) << shift
    # For non-player slots branch straight to the common success return.
    assert aligned[1582] & 65535 == 15
    final[1582] = (final[1582] & 0xFFFF0000) | (2140 - 1583)
    return src, aligned, final, reloc, origins


def rows(o, elf):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    from tools.experiments.game_actor_state_tick_integration import (
        symbol_rows,
        ELF_HEADER,
        SECTION_HEADER,
    )
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    image = elf.read_bytes()
    symbols = {n: r[1] for _, n, r, _ in symbol_rows(image) if n}
    anchor = symbols["jtbl_8009DF50_game"]
    assert anchor == 0x8009DF50
    symbols[".rodata"] = anchor
    raw, refs = payload(o, "func_15097A8C")
    src, aligned, final, rel, origins = schedule(raw, refs)

    def bind(w):
        return bound_blob(struct.pack(">2146I", *w), rel, symbols, elf_order=True)

    before, after = bind(aligned), bind(final)
    full = len(src) == 2146
    assert digest(struct.pack(">2146I", *before)) == (FULL_HASHES[2] if full else HASHES[3])
    assert digest(struct.pack(">2146I", *after)) == HASHES[2]
    assert sum(x == y for x, y in zip(before, after)) == (1912 if full else 1907)
    # Verify both tables and the five intervening float constants. The next
    # provider's main table must still begin at offset 0x264.
    hdr = ELF_HEADER.unpack_from(image)

    def section(data, header, i):
        return SECTION_HEADER.unpack_from(data, header[6] + i * header[11])

    sec = next(
        s
        for s in (section(image, hdr, i) for i in range(hdr[12]))
        if s[1] == 1 and s[3] <= anchor and anchor + 0x264 <= s[3] + s[5]
    )
    at = sec[4] + anchor - sec[3]
    bank = image[at : at + 0x264]
    obj = o.read_bytes()
    h = ELF_HEADER.unpack_from(obj)
    names = section(obj, h, h[13])
    ro = next(
        s
        for s in (section(obj, h, i) for i in range(h[12]))
        if obj[names[4] + s[0] :].split(b"\0", 1)[0] == b".rodata"
    )
    compact = obj[ro[4] : ro[4] + ro[5]]
    base = int(
        next(
            line.split()[1]
            for line in sp.check_output(["readelf", "-sW", o], text=True).splitlines()
            if line.endswith(" func_15097A8C")
        ),
        16,
    )
    records = (
        sp.check_output(["readelf", "-rW", o], text=True)
        .split("Relocation section '.rel.rodata'")[1]
        .split("Relocation section")[0]
    )
    offsets = [
        int(x, 16)
        for x in re.findall(
            r"([0-9a-f]{8})\s+\w+\s+R_MIPS_32\s+00000000\s+\.text\b", records
        )
    ]
    assert offsets[:149] == list(range(0, 568, 4)) + list(range(584, 608, 4)) + [612]
    assert compact[568:584] == bank[568:584] and compact[608:612] == bank[608:612]
    for offset, table in zip((0, 584), TARGETS):
        for i, t in enumerate(table):
            addr = offset + i * 4
            raw_off = struct.unpack_from(">I", compact, addr)[0] - base
            assert raw_off % 4 == 0 and 0 <= raw_off < len(raw)
            assert origins[raw_off // 4] == t
            assert struct.unpack_from(">I", bank, addr)[0] == 0x15097A8C + t * 4
    verify(before, after, TARGETS, ARGC)
    out = []
    for i, at in enumerate(origins):
        assert refs.get(4 * i) == rel.get(4 * at)
        inserted = not full and at + 1 in (1269, 1272)
        if src[i] == final[at] and not inserted:
            continue
        desc = ":".join(refs[4 * i][0]) if 4 * i in refs else "-"
        why = "Restore actor command register allocation and scheduling"
        if inserted:
            why = "Restore actor speed conversion COP1 issue spacing"
        elif src[i] != aligned[at]:
            why = "Adjust branch across actor speed conversion delay slots"
        elif at == 1582:
            why = "Use common success return for non-player actors"
        extra = f"0x{final[at+1]:08X}" if inserted else ""
        out.append(
            f"generated_C4DC0,func_15097A8C,{hex(4*i)},0x{src[i]:08X},0x{final[at]:08X},{desc},{desc},{why},{extra},,false"
        )
    assert len(out) == (234 if full else 345)
    return out


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    for row in rows(Path(sys.argv[1]), Path(sys.argv[2])):
        print(row)
