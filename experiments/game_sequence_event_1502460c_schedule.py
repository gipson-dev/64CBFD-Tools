"""Check and reproduce the US sequence dispatcher scheduling ledger.

Run with the unpatched IDO -Olimit 5000 compact owner and a US project ELF.
The ELF supplies relocation addresses. No instruction words are copied from it.
The register comparison assumes ordinary mapped memory and o32 helper contracts.
It checks ordered stores (including outgoing stack words) and register arguments.
"""

from collections import deque, Counter
from pathlib import Path
import hashlib
import re
import struct
import subprocess as sp
import sys

# Word offsets of the 24 command 108 destinations and helper argument counts.
TARGETS = (
    709,
    737,
    771,
    782,
    801,
    805,
    811,
    815,
    826,
    830,
    865,
    875,
    880,
    884,
    888,
    892,
    897,
    902,
    907,
    911,
    916,
    926,
    937,
    945,
)
ARGC = {
    0x10011FB0: 1,
    0x1501C730: 5,
    0x15023440: 2,
    0x150234A4: 2,
    0x15023BB0: 11,
    0x1503195C: 3,
    0x15052F9C: 10,
    0x15053430: 1,
    0x1505959C: 2,
    0x15060F28: 2,
    0x15073F1C: 0,
    0x1507E7E4: 5,
    0x1507EB4C: 2,
    0x15083568: 4,
    0x150836CC: 2,
    0x15083FB0: 1,
    0x15093818: 1,
    0x150B648C: 1,
    0x150B7220: 4,
    0x150C5C74: 1,
    0x150C5C9C: 1,
    0x150C851C: 1,
    0x150E0300: 0,
    0x150F5340: 0,
    0x150F5420: 4,
    0x150FAA40: 2,
    0x150FAD28: 0,
    0x1510A930: 3,
    0x1510B458: 3,
    0x151149AC: 1,
    0x15147D64: 2,
    0x151494E0: 2,
    0x1514D3B0: 4,
    0x1515F170: 2,
    0x151616D0: 3,
    0x151645C4: 1,
    0x15169040: 2,
    0x1516A7B0: 6,
    0x1516D2E0: 1,
    0x1516D378: 1,
    0x1516D3C4: 1,
    0x1517F488: 6,
    0x1517F720: 5,
    0x1518D1C0: 7,
    0x1518F45C: 2,
    0x1518F51C: 10,
    0x1519003C: 2,
    0x15190518: 1,
    0x15191B8C: 2,
    0x151937F4: 3,
    0x1519D030: 6,
    0x151A4FD0: 8,
    0x151A9390: 9,
    0x151BE850: 7,
    0x151C970C: 2,
    0x151C9DE8: 5,
    0x151C9ED4: 1,
    0x151CD35C: 1,
    0x151CD394: 1,
    0x151DE7D4: 0,
    0x151E53E8: 1,
}


def schedule(raw, refs):
    assert (
        hashlib.sha256(raw).hexdigest()
        == "ae9691d91e03a965a8b98cd4aecc1a9738d962f6dbbe1271db4fc0739f18dea3"
    )
    assert (
        hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        == "a4982e4d69cb98d3f757b43b9f10e61bb6f14963ee99491b731a2c77604faa91"
    )
    src = struct.unpack(">2032I", raw)
    w = list(src)
    order = list(range(len(w)))

    def move(start, *origins):
        assert sorted(origins) == list(range(start, start + len(origins)))
        for k, i in enumerate(origins, start):
            w[k] = src[i]
            order[k] = i

    def reg(old, new, rs=(), rt=(), rd=()):
        for shift, indices in ((21, rs), (16, rt), (11, rd)):
            for i in indices:
                assert w[i] >> shift & 31 == old, (i, shift, old)
                w[i] ^= (old ^ new) << shift

    def branch(i, opcode, s, t, dest):
        assert not refs.get(4 * i)
        w[i] = opcode << 26 | s << 21 | t << 16 | ((dest - i - 1) & 65535)

    # Tag 13 returns one on failed lookup. Delay writing v0 until the last store.
    branch(305, 20, 2, 0, 2026)
    w[306] = src[323]
    move(323, 324, 325, 326, 328, 327, 323)
    reg(8, 2, rs=[326])
    # Move call setup below the null actor check.
    move(332, 334, 332, 336, 337, 338, 333, 335)
    branch(332, 5, 17, 0, 336)
    branch(334, 4, 0, 0, 2026)
    reg(7, 4, rs=[406, 467], rt=[371])
    reg(4, 7, rs=[433, 986], rt=[420])
    move(531, 535, 534, 531, 532, 533)
    reg(2, 3, rs=[724, 726, 728, 730, 752, 756, 760], rd=[723, 751])
    # Case two defaults to 44, overriding it with 43 for a nonzero flag.
    move(773, 776, 773, 775, 774, 777)
    branch(774, 4, 13, 0, 778)
    w[775] = 0
    branch(776, 4, 0, 0, 778)
    move(960, 962, 961, 960)
    reg(16, 3, rs=[968, 970], rt=[965])
    move(1074, 1076, 1077, 1078, 1079, 1080, 1074, 1075)
    branch(1074, 5, 17, 0, 1078)
    branch(1076, 4, 0, 0, 2026)
    reg(
        16,
        2,
        rs=[1081, 1083, 1085, 1087, 1099],
        rt=[1078, 1088, 1090, 1092, 1094, 1096, 1097],
    )
    reg(4, 7, rs=[1242, 1835])
    reg(7, 4, rs=[1263])
    # Command 75 combines three disjoint fields. Exchange the two OR inputs.
    move(1364, 1365, 1364)
    reg(13, 14, rs=[1363], rt=[1361])
    reg(25, 13, rs=[1366], rt=[1362])
    reg(15, 25, rt=[1363, 1364])
    reg(14, 24, rd=[1364])
    reg(13, 25, rt=[1365, 1368])
    reg(24, 15, rt=[1366])
    reg(14, 15, rs=[1367])
    reg(2, 13, rd=[1367])
    reg(15, 13, rs=[1369])
    reg(2, 15, rt=[1369])
    reg(25, 24, rt=[1371], rd=[1369])
    # t8/t9 allocation through the track, animation and fade handlers.
    reg(
        24,
        25,
        rs=[1392, 1489, 1595, 1634, 1666, 1685, 1687, 1724],
        rt=[
            1389,
            1428,
            1433,
            1448,
            1451,
            1486,
            1518,
            1526,
            1592,
            1605,
            1608,
            1616,
            1620,
            1631,
            1643,
            1645,
            1684,
            1685,
            1722,
        ],
        rd=[1665, 1737, 1804],
    )
    reg(
        25,
        24,
        rs=[1417, 1677, 1729],
        rt=[
            1446,
            1453,
            1467,
            1470,
            1498,
            1517,
            1524,
            1541,
            1578,
            1600,
            1601,
            1615,
            1621,
            1632,
            1635,
            1642,
            1646,
            1659,
            1665,
            1715,
            1718,
            1726,
            1745,
            1747,
            1812,
            1814,
        ],
        rd=[1416, 1496, 1540, 1676],
    )
    reg(24, 25, rt=[1738])
    reg(24, 25, rs=[1806])
    reg(3, 8, rt=[1547], rd=[1531])
    reg(2, 3, rs=[1534, 1537], rt=[1532])
    move(1556, 1560, 1557, 1558, 1559, 1561, 1556)
    reg(24, 25, rt=[1558, 1559])
    reg(2, 3, rt=[1574])
    reg(16, 6, rt=[1575])
    branch(1577, 4, 3, 0, 1581)
    move(1579, 1583, 1579, 1580, 1582, 1581)
    reg(25, 24, rt=[1583])
    branch(1579, 4, 0, 0, 1581)
    reg(2, 3, rs=[1580])
    reg(16, 6, rd=[1580])
    move(1796, 1798, 1797, 1796)
    reg(2, 14, rs=[1823], rt=[1820])
    reg(7, 25, rt=[1822, 1824])
    reg(
        24,
        13,
        rt=[1823, 1827, 1864, 1895, 1897, 1913, 1916, 1973, 2004, 2010],
        rs=[1915, 1916, 1917, 2007],
        rd=[1863, 1915, 1970],
    )
    reg(
        14,
        24,
        rt=[1831, 1865, 1867, 1940, 1941, 1944, 1991, 2011, 2013],
        rs=[1834, 1899, 1941, 1993],
        rd=[1897],
    )
    reg(
        13,
        15,
        rt=[1844, 1879, 1881, 1912, 1914, 1954, 1994, 2017, 2020],
        rs=[1846, 1956, 1996],
    )
    reg(15, 14, rt=[1860, 1896, 1899, 1917, 1918, 1983, 1986, 2007], rs=[1862, 2008])
    return src, w, order


def verify(left, right, targets, argc):
    assert len(left) == len(right) == 2032
    assert len(targets) == len(set(targets)) == 24
    seen = [set(), set()]
    calls = set()

    def step(code, pc, regs, side):
        effects = []
        reads = []

        def data(i):
            seen[side].add(i)
            ins = code[i]
            op = ins >> 26
            s = ins >> 21 & 31
            t = ins >> 16 & 31
            d = ins >> 11 & 31
            fn = ins & 63
            x, y = regs[s], regs[t]
            imm = ins & 65535
            if not ins:
                return
            if op == 0:
                if fn in (0, 3):
                    regs[d] = (fn, "shift", y, ins >> 6 & 31)
                elif fn == 18:
                    regs[d] = regs[64]
                elif fn in (25, 26):
                    regs[64] = ("lo", fn, x, y)
                elif fn in (33, 35, 36, 37, 39, 42):
                    if fn == 37 and not t:
                        regs[d] = x
                    elif fn == 37:
                        regs[d] = ("or", frozenset([x, y]))
                    else:
                        regs[d] = ("alu", fn, x, y)
                else:
                    raise ValueError((i, hex(ins)))
            elif op in (9, 10, 11, 12, 13, 14, 15):
                regs[t] = ("imm", op, x, imm)
            elif op in (32, 33, 35, 36, 37, 49):
                load = ("read", len(effects), op, x, imm)
                reads.append(load)
                regs[t + 32 * (op == 49)] = load
            elif op in (40, 41, 43, 57):
                effects.append(("store", op, x, imm, regs[t + 32 * (op == 57)]))
            elif op == 17:
                if s == 4:
                    regs[32 + d] = y
                elif s == 0:
                    regs[t] = regs[32 + d]
                else:
                    assert (s, fn) in ((16, 13), (20, 32))
                    regs[32 + (ins >> 6 & 31)] = ("float", s, fn, regs[32 + d])
            else:
                raise ValueError((i, hex(ins)))
            assert regs[0] == 0, (i, hex(ins), regs[0])

        for _ in range(2032):
            seen[side].add(pc)
            v = code[pc]
            op = v >> 26
            s = v >> 21 & 31
            t = v >> 16 & 31
            if op in (1, 4, 5, 6, 7, 20, 21, 22, 23):
                dest = pc + 1 + struct.unpack(">h", struct.pack(">H", v & 65535))[0]
                if v >> 16 == 0x1000:
                    data(pc + 1)
                    pc = dest
                    continue
                pred = (
                    ("eq", regs[s], regs[t])
                    if op in (4, 5, 20, 21)
                    else ("test", op, t, regs[s])
                )
                before = regs.copy()
                beforeEffects = effects.copy()
                data(pc + 1)
                taken = (dest, regs, effects.copy())
                other = (
                    pc + 2,
                    before if op >= 20 else regs,
                    beforeEffects if op >= 20 else effects.copy(),
                )
                paths = [taken, other] if op not in (5, 21) else [other, taken]
                return pred, paths, reads
            if op == 3:
                calls.add(pc)
                addr = (v & 0x3FFFFFF) * 4 | 0x10000000
                regs[31] = ("ra", pc + 2)
                data(pc + 1)
                args = tuple(regs[4 : 4 + min(4, argc[addr])])
                action = ("call", pc, addr, args, regs[29])
                for r in [*range(1, 16), 24, 25, *range(32, 52), 64]:
                    regs[r] = ("result", r, pc)
                return action, [(pc + 2, regs, effects)], reads
            if op == 0 and v & 63 == 8:
                jump = regs[s]
                data(pc + 1)
                if pc == 707:
                    return (
                        ("switch", jump),
                        [(q, regs, effects) for q in targets],
                        reads,
                    )
                assert pc == 2030 and s == 31
                return (
                    (
                        "return",
                        jump,
                        regs[2],
                        tuple(regs[16:24]),
                        tuple(regs[28:32]),
                        tuple(regs[52:64]),
                        effects,
                    ),
                    [],
                    reads,
                )
            data(pc)
            pc += 1
        raise ValueError("unbounded linear block")

    # At each join retain only register equalities true on every incoming edge.
    identity = frozenset((i, i) for i in range(65))
    pending = deque([(0, 0, identity, None)])
    known = {}
    steps = 0
    extras = set()
    while pending:
        a, b, relation, saved = pending.popleft()
        key = a, b
        if saved is None and key in known:
            relation = relation & known[key]
            if relation == known[key]:
                continue
        if saved is None:
            known[key] = relation
        steps += 1
        lhs = list(range(65))
        rhs = list(range(65, 130))
        for p, q in sorted(relation):
            new, old = sorted((rhs[q], lhs[p]))
            lhs = [new if v == old else v for v in lhs]
            rhs = [new if v == old else v for v in rhs]
        if saved is not None:
            lhs, rhs = saved
        act, x, rx = step(left, a, lhs, 0)
        alt, y, ry = step(right, b, rhs, 1)
        assert act == alt, (key, act, alt)
        assert len(x) == len(y)
        if Counter(rx) != Counter(ry):
            # On a null primary the unguarded code speculatively reads
            # incoming a1 from the o32 spill slot, frame size + 4.
            assert key in ((331, 331), (338, 336)), key
            extra = Counter({("read", 0, 35, 29, 344 + 4): 1})
            first, second = (rx, ry) if key == (331, 331) else (ry, rx)
            assert Counter(first) == Counter(second) + extra
            extras.add(key)
        for (i, m, u), (j, n, v) in zip(x, y):
            assert u == v, (key, u, v)
            match = frozenset(
                (p, q) for p, r in enumerate(m) for q, z in enumerate(n) if r == z
            )
            save = (
                (m.copy(), n.copy())
                if act[0] in ("eq", "test") and (i != j or i in (1557, 1797))
                else None
            )
            if save is not None:
                assert not u and not v, (i, j, u, v)
            pending.append((i, j, match, save))
    assert extras == {(331, 331), (338, 336)} and len(calls) == 82
    assert len(seen[0]) == 1978 and len(seen[1]) == 1979, seen[0] ^ seen[1]
    assert len(known) == 472 and steps == 506
    return seen


def rows(o, elf):
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    syms = {n: r[1] for _, n, r, _ in symbol_rows(elf.read_bytes()) if n}
    assert syms["jtbl_80096B80_game"] == 0x80096B80
    syms[".rodata"] = syms["jtbl_80096B80_game"]
    raw, refs = payload(o, "func_1502460C")
    src, w, order = schedule(raw, refs)
    assert sorted(order) == list(range(len(w)))
    assert len(refs) == 278 and all(len(v) == 1 for v in refs.values())
    rel = {4 * i: refs[4 * j] for i, j in enumerate(order) if 4 * j in refs}
    original = bound_blob(raw, refs, syms, elf_order=True)
    packed = struct.pack(">2032I", *w)
    final = bound_blob(packed, rel, syms, elf_order=True)
    assert (
        hashlib.sha256(struct.pack(">2032I", *final)).hexdigest()
        == "7d501c5c401b362335ebd61ee6a6acfaf563922fe0b7a81c4dfbf59b96931d55"
    )
    assert sum(x == y for x, y in zip(original, final)) == 1827
    r = sp.check_output(["readelf", "-rW", o], text=True)
    sym = sp.check_output(["readelf", "-sW", o], text=True)
    base = int(
        next(
            row.split()[1] for row in sym.splitlines() if row.endswith(" func_1502460C")
        ),
        16,
    )
    rels = r.split("Relocation section '.rel.rodata'")[1].split("Relocation section")[0]
    rows = re.findall(r"([0-9a-f]{8})\s+\w+\s+R_MIPS_32\s+00000000\s+\.text\b", rels)
    assert [int(i, 16) for i in rows] == list(range(0, 96, 4))
    x = sp.check_output(["readelf", "-x", ".rodata", o], text=True)
    table = [
        int(t, 16) - base + 0x1502460C
        for row in x.splitlines()
        if row.strip().startswith("0x")
        for t in row.split()[1:5]
    ]

    assert table == [0x1502460C + 4 * i for i in TARGETS]
    p, q = verify(original, final, TARGETS, ARGC)
    assert q - p == {777} and not p - q

    def desc(i):
        return ":".join(refs[4 * i][0]) if 4 * i in refs else "-"

    out = []
    for i, (x, y) in enumerate(zip(src, w)):
        old, new = desc(i), desc(order[i])
        if x == y and old == new:
            continue
        why = "Normalize sequence event register allocation"
        if 305 <= i <= 338 or 773 <= i <= 777 or 1074 <= i <= 1080 or 1577 <= i <= 1583:
            why = "Restore sequence branch delay and argument scheduling"
        elif 1361 <= i <= 1371:
            why = "Restore packed event bitfield order and temporaries"
        elif order[i] != i:
            why = "Restore independent sequence argument and load scheduling"
        out.append(
            f"generated_50D80,func_1502460C,{hex(i*4)},0x{x:08X},0x{y:08X},{old},{new},{why},,,false"
        )

    assert len(out) == 205
    return out


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if len(sys.argv) != 3:
        raise SystemExit("usage: game_sequence_event_1502460c_schedule.py COMPACT ELF")
    for row in rows(Path(sys.argv[1]), Path(sys.argv[2])):
        print(row)
