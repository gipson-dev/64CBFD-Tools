"""Reproduce the IDO steering schedule. Inputs are the compiler payload and relocations."""

import struct, hashlib


def rows(raw, refs):
    assert (
        hashlib.sha256(raw).hexdigest()
        == "2d1c3a46b4bc6de06449c5f04ac61406c090cdc48da732e23896b5fa412e201a"
    )
    assert (
        hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        == "fe3caa24c5f8084867f638acfc4f4e12a31e6b51b89c3900fce78a74aa9ba592"
    )
    b = struct.unpack(">1601I", raw)

    def branch(w):
        return w >> 26 in (1, 4, 5, 6, 7, 20, 21, 22, 23) or w >> 21 == 0x228

    def dest(i, v):
        return i + 1 + ((v & 65535) ^ 32768) - 32768

    def delay(b):
        assert len(b) == 1602
        assert [dest(i, b[i]) for i in (834, 893, 1520)] == [864, 915, 1536]
        assert b[834] >> 16 == b[1520] >> 16 == 0x1000 and b[893] >> 26 == 5
        assert [b[i] >> 26 for i in (835, 864, 894, 915, 1521, 1536)] == [
            40,
            36,
            15,
            36,
            57,
            0,
        ]
        assert (
            b[835] & 65535 == b[864] & 65535
            and (b[835] >> 21 & 31) == (b[864] >> 21 & 31) == 29
        )
        assert b[1536] == 0x02002025
        assert b[894] >> 16 & 31 == b[916] >> 21 & 31
        # Retain a source index map for moving the path address relocation.
        order = (
            list(range(834))
            + [835, 834, 864]
            + list(range(836, 894))
            + [915]
            + list(range(895, 916))
            + [894]
            + list(range(916, 1520))
            + [1521, 1520, 1536]
            + list(range(1522, len(b)))
        )
        pos = {i: k for k, i in enumerate(order)}
        w = [b[i] for i in order]
        for k, i in enumerate(order):
            if not branch(b[i]):
                continue
            t = dest(i, b[i])
            assert t not in (834, 835, 894, 1520, 1521)
            if i == 893:
                w[k] += 16 << 26
            if i == 894:
                raise AssertionError
            if i != 893:
                assert t != 915
            target = pos[t] + (i in (834, 893, 1520))
            w[k] = (w[k] & 0xFFFF0000) | ((target - k - 1) & 65535)
        return w, order

    # Split the trigger-radius register before scaling and move the
    # shift from the delay slot to the non-sentinel path.
    def prep(b):
        assert len(b) == 1601 and b[403] == 0x000260C0
        order = list(range(407)) + [403] + list(range(407, len(b)))
        pos = {i: k for k, i in enumerate(order)}
        w = [b[i] for i in order]
        for k, i in enumerate(order):
            if not branch(b[i]):
                continue
            target = dest(i, b[i])
            assert target != 403
            w[k] = (w[k] & 0xFFFF0000) | (
                ((407 if target == 407 else pos[target]) - k - 1) & 65535
            )
        w[403] = 2 << 21 | 3 << 11 | 37
        w[407] = w[407] + (1 << 16)
        return w, order

    p, src = prep(b)
    w, order = delay(p)

    def finish(w, order):
        def perm(first, ls):
            assert sorted(ls) == list(range(first, first + len(ls)))
            for ar in [w, order]:
                ar[first : first + len(ls)] = [ar[j] for j in ls]

        # Compute the scale in the conditional delay. Only the non-sentinel path uses it.
        perm(96, [100, 96, 97, 98, 99])
        w[95] += 1
        w[99] -= 1
        # Free v1 for angle comparison by retaining the original field in a0.
        assert w[472] == 0x92030237 and w[478] == 0x24040002 and w[489] == w[496]
        w[472] += 1 << 16
        w[474] += 1 << 21
        w[489] = w[478]
        w[478] = w[477]
        w[477] = 4 << 21 | 3 << 11 | 37
        w[488] -= (16 << 26) + 1
        # A byte load already zero-extends. Copy into a1 before testing the speed.
        assert w[1237] == 0x304500FF
        perm(1232, [1237, 1232, 1233, 1234, 1235, 1236])
        w[1232] = 2 << 21 | 5 << 11 | 37
        w[1235] -= 1

    finish(w, order)

    # Reschedule the view matrix, waypoint and tracking calculations.
    # Move the spill slots with every consumer, including pointer arguments.
    def arrange(w, order):
        def perm(first, ls):
            assert sorted(ls) == list(range(first, first + len(ls)))
            for ar in (w, order):
                ar[first : first + len(ls)] = [ar[j] for j in ls]

        perm(531, [532, 531])
        perm(637, [638, 642, 639, 640, 641, 637])
        perm(
            783,
            [
                784,
                783,
                785,
                786,
                787,
                789,
                790,
                791,
                792,
                788,
                795,
                796,
                797,
                798,
                799,
                800,
                801,
                802,
                804,
                805,
                793,
                794,
                803,
                807,
                806,
            ],
        )
        perm(910, [911, 913, 910, 912])
        perm(919, [920, 919])
        perm(1043, [1058, *range(1043, 1055), 1057, 1055, 1060, 1056, 1059])
        assert w[1069] & 65535 == 332 and w[1006] & 65535 == 332
        w[1069] = 0
        perm(
            1276,
            [
                1282,
                1277,
                1278,
                1283,
                1276,
                1281,
                1285,
                1279,
                1284,
                1286,
                1287,
                1288,
                1289,
                1290,
                1291,
                1292,
                1280,
            ],
        )
        for i in (
            570,
            577,
            775,
            776,
            782,
            783,
            785,
            788,
            789,
            792,
            793,
            797,
            823,
            843,
            847,
            980,
            981,
            984,
            985,
            995,
            999,
            1121,
            1165,
            1200,
            1445,
            1475,
            1476,
            1484,
            1488,
            1489,
            1491,
            1534,
            1547,
        ):
            off = w[i] & 65535
            assert w[i] >> 21 & 31 == 29
            delta = {236: 164, 126: 6, 108: 8, 104: 8, 112: 8}.get(off, 4)
            w[i] -= delta

    arrange(w, order)

    # Each group changes a single register field. The control-flow check
    # below verifies reaching definitions across branches and calls.
    def rename(shift, old, new, indices):
        for i in indices:
            assert w[i] >> shift & 31 == old
            w[i] ^= (old ^ new) << shift

    rename(16, 2, 3, [37, 47, 110, 1257, 1273, 1288, 1299])
    rename(21, 2, 3, [40, 41, 43, 45, 92, 111, 114, 121, 1263, 1265])
    rename(11, 2, 3, [52, 1271])
    rename(16, 3, 2, [74, 108, 1255, 1271])
    rename(21, 3, 2, [75, 1259])
    rename(16, 2, 5, [347])
    rename(21, 2, 5, [350, 352])
    rename(16, 4, 12, [498, 1003, 1006])
    rename(16, 3, 4, [521, 525, 570, 577, 597])
    rename(21, 3, 4, [525, 528, 532, 535, 538, 541, 597])
    rename(16, 13, 14, [531])
    rename(16, 14, 13, [532])
    rename(16, 4, 3, [555, 558, 559, 562, 571, 584, 589, 1180])
    rename(11, 4, 3, [560])
    rename(21, 4, 3, [561, 563, 583, 585, 1181, 1188])
    rename(16, 8, 6, [783, 795, 1011, 1016, 1017, 1020, 1034, 1056, 1058, 1442])
    rename(16, 6, 8, [784])
    rename(6, 14, 10, [787])
    rename(16, 14, 10, [789, 802])
    rename(16, 10, 6, [790, 806, 828, 977, 994, 999, 1000])
    rename(
        16,
        4,
        6,
        [
            791,
            1157,
            1184,
            1247,
            1251,
            1297,
            1345,
            1360,
            1385,
            1387,
            1425,
            1429,
            1443,
            1490,
            1537,
            1538,
        ],
    )
    rename(11, 10, 4, [791, 804, 1057])
    rename(6, 12, 8, [791])
    rename(16, 8, 4, [792])
    rename(16, 12, 8, [793, 805])
    rename(
        11,
        6,
        4,
        [
            795,
            931,
            933,
            969,
            974,
            987,
            1000,
            1068,
            1070,
            1094,
            1101,
            1293,
            1295,
            1360,
            1370,
            1372,
            1419,
            1433,
            1562,
            1563,
            1578,
        ],
    )
    rename(6, 16, 4, [795])
    rename(16, 16, 4, [797, 801])
    rename(11, 4, 10, [803, 979, 1441])
    rename(16, 4, 10, [807, 909, 912, 929, 939, 982, 1001])
    rename(
        16,
        6,
        4,
        [
            809,
            910,
            913,
            985,
            996,
            1096,
            1097,
            1101,
            1174,
            1231,
            1233,
            1357,
            1380,
            1400,
            1421,
            1436,
            1474,
            1477,
            1519,
            1581,
            1599,
        ],
    )
    rename(11, 10, 6, [815, 926, 928, 936, 938, 975, 998])
    rename(6, 4, 10, [928, 938, 998])
    rename(16, 13, 24, [980, 993, 1073, 1084, 1087, 1128, 1142, 1161, 1164, 1167])
    rename(16, 25, 13, [981, 991, 1102, 1168])
    rename(6, 6, 4, [982, 1107, 1171, 1379, 1399, 1518, 1558, 1562, 1596, 1598])
    rename(11, 15, 14, [989, 1194, 1301])
    rename(
        21,
        15,
        14,
        [
            990,
            1077,
            1126,
            1150,
            1194,
            1195,
            1198,
            1268,
            1302,
            1320,
            1331,
            1393,
            1435,
            1438,
            1543,
        ],
    )
    rename(16, 6, 10, [1009, 1019, 1059])
    rename(11, 6, 10, [1013, 1020, 1034])
    rename(6, 10, 4, [1013])
    rename(16, 10, 4, [1014, 1055])
    rename(6, 4, 8, [1016, 1020, 1058])
    rename(16, 4, 8, [1018, 1022, 1041, 1061])
    rename(16, 9, 25, [1023, 1103, 1133, 1147, 1189, 1190, 1191])
    rename(21, 9, 25, [1025, 1105, 1134, 1148, 1197])
    rename(16, 10, 9, [1025, 1118, 1121, 1134, 1135, 1148, 1149, 1192, 1194])
    rename(21, 10, 9, [1026, 1191])
    rename(11, 0, 4, [1028])
    rename(11, 10, 0, [1029])
    rename(6, 6, 10, [1031, 1057])
    rename(11, 8, 6, [1032])
    rename(11, 4, 8, [1038])
    rename(16, 14, 12, [1039, 1040, 1054, 1123, 1138, 1153, 1514, 1518])
    rename(21, 14, 12, [1040, 1125, 1140, 1154])
    rename(16, 11, 10, [1042, 1045, 1046, 1048, 1050, 1052, 1122, 1136, 1151])
    rename(11, 12, 11, [1045, 1046, 1047, 1048, 1049, 1050, 1051, 1052, 1053, 1136])
    rename(21, 12, 11, [1046, 1048, 1050, 1052, 1054, 1130, 1153])
    rename(16, 12, 11, [1047, 1049, 1051, 1053, 1124, 1127, 1137, 1141, 1152])
    rename(16, 10, 12, [1070])
    rename(
        16,
        15,
        14,
        [1074, 1125, 1144, 1193, 1195, 1267, 1319, 1392, 1434, 1435, 1476, 1479, 1542],
    )
    rename(16, 24, 15, [1077, 1150])
    rename(21, 24, 15, [1078, 1136])
    rename(
        11,
        8,
        10,
        [
            1087,
            1089,
            1156,
            1223,
            1281,
            1284,
            1303,
            1305,
            1362,
            1373,
            1384,
            1387,
            1405,
            1420,
            1443,
            1490,
            1560,
            1581,
            1584,
        ],
    )
    rename(21, 13, 24, [1088, 1131, 1145])
    rename(6, 4, 6, [1089, 1092, 1098, 1295, 1372, 1375])
    rename(
        11,
        10,
        8,
        [
            1090,
            1098,
            1107,
            1168,
            1171,
            1230,
            1233,
            1377,
            1396,
            1399,
            1436,
            1519,
            1554,
            1558,
            1571,
            1586,
            1587,
        ],
    )
    rename(
        16,
        10,
        8,
        [
            1092,
            1095,
            1098,
            1099,
            1107,
            1286,
            1306,
            1358,
            1362,
            1379,
            1413,
            1415,
            1431,
            1444,
            1573,
        ],
    )
    rename(
        11,
        4,
        6,
        [
            1092,
            1096,
            1104,
            1158,
            1185,
            1375,
            1379,
            1412,
            1415,
            1486,
            1565,
            1567,
            1579,
            1583,
        ],
    )
    rename(6, 8, 10, [1096, 1101, 1521, 1577])
    rename(
        16,
        8,
        10,
        [1100, 1104, 1158, 1225, 1346, 1375, 1407, 1422, 1487, 1522, 1562, 1586],
    )
    rename(21, 25, 13, [1103, 1133, 1147])
    rename(16, 12, 4, [1108])
    rename(11, 6, 12, [1108])
    rename(21, 11, 10, [1124])
    rename(11, 24, 15, [1130, 1149])
    rename(11, 25, 13, [1132, 1146, 1167])
    rename(11, 11, 10, [1135, 1150])
    rename(11, 10, 9, [1190, 1191, 1192])
    rename(16, 11, 15, [1196, 1198, 1302, 1303, 1336, 1386, 1391, 1393, 1488, 1543])
    rename(
        16, 12, 10, [1200, 1201, 1258, 1269, 1270, 1307, 1323, 1454, 1496, 1498, 1546]
    )
    rename(
        16, 14, 11, [1211, 1214, 1250, 1254, 1308, 1338, 1341, 1397, 1398, 1455, 1549]
    )
    rename(
        16,
        25,
        24,
        [
            1215,
            1217,
            1282,
            1313,
            1316,
            1344,
            1347,
            1348,
            1350,
            1352,
            1354,
            1408,
            1461,
            1500,
        ],
    )
    rename(21, 14, 11, [1216, 1274, 1309, 1499, 1550])
    rename(16, 13, 12, [1216, 1274, 1310, 1312, 1402, 1499, 1575, 1579])
    rename(21, 13, 12, [1217, 1277, 1316, 1342, 1403, 1500, 1582])
    rename(
        16,
        9,
        13,
        [
            1252,
            1256,
            1259,
            1278,
            1281,
            1285,
            1298,
            1322,
            1349,
            1351,
            1353,
            1355,
            1409,
            1460,
            1465,
            1468,
            1471,
            1493,
            1507,
        ],
    )
    rename(21, 9, 13, [1256, 1298, 1299, 1317, 1348, 1350, 1352, 1354, 1356, 1410])
    rename(11, 10, 25, [1259, 1299, 1471])
    rename(21, 10, 25, [1260, 1300, 1318, 1343, 1426, 1472])
    rename(16, 7, 6, [1260, 1261, 1265, 1318, 1320])
    rename(21, 7, 6, [1261, 1262, 1314])
    rename(16, 24, 9, [1262, 1300, 1324, 1368, 1370, 1475, 1480, 1535, 1536])
    rename(21, 24, 9, [1264, 1301, 1319, 1371, 1430])
    rename(11, 7, 6, [1264])
    rename(16, 6, 5, [1266])
    rename(21, 6, 5, [1267, 1282])
    rename(21, 12, 10, [1270, 1273, 1308, 1334, 1394, 1549])
    rename(16, 11, 4, [1272, 1275])
    rename(11, 14, 11, [1273, 1454, 1498])
    rename(11, 4, 15, [1275])
    rename(16, 15, 25, [1276, 1287])
    rename(16, 4, 15, [1277, 1290])
    rename(11, 25, 24, [1277])
    rename(21, 25, 24, [1278, 1296, 1409, 1464, 1501])
    rename(21, 11, 15, [1279, 1323, 1391, 1452, 1498, 1544])
    rename(11, 5, 4, [1279])
    rename(16, 10, 11, [1280])
    rename(21, 10, 11, [1283])
    rename(16, 24, 12, [1283, 1292])
    rename(6, 10, 8, [1284, 1305, 1443, 1516, 1583, 1586])
    rename(21, 15, 25, [1287, 1288])
    rename(11, 11, 9, [1288])
    rename(21, 11, 9, [1289])
    rename(16, 12, 14, [1289])
    rename(21, 12, 14, [1290])
    rename(11, 14, 15, [1290])
    rename(21, 14, 15, [1291])
    rename(16, 13, 10, [1291, 1293])
    rename(11, 9, 13, [1316, 1347, 1348, 1349, 1350, 1351, 1352, 1353, 1354, 1355])
    rename(16, 10, 25, [1317, 1339, 1343, 1356, 1411, 1418, 1423, 1525, 1528])
    rename(11, 24, 9, [1318, 1404])
    rename(11, 11, 15, [1321, 1450])
    rename(11, 13, 12, [1341])
    rename(11, 12, 10, [1393, 1453])
    rename(16, 12, 2, [1513, 1516])
    rename(11, 12, 2, [1516])
    rename(11, 14, 12, [1518])
    rename(11, 16, 14, [1556])
    rename(16, 16, 14, [1563, 1587])
    rename(6, 0, 2, [1563])
    rename(16, 0, 2, [1567])
    rename(11, 0, 2, [1568, 1573])
    rename(6, 14, 0, [1568, 1573])
    rename(11, 14, 0, [1577])
    from collections import defaultdict, deque

    def flow(code, labels):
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
                if f in (0, 3):
                    calc(z, t)
                elif f in (25, 26):
                    calc(65, s, t)
                    state[66] = state[65]
                elif f in (16, 18):
                    calc(z, 65 if f == 16 else 66)
                elif f == 37 and t == 0:
                    if z:
                        state[z] = state[s]
                elif f in (33, 35, 36, 37, 42):
                    calc(z, s, t)
                elif f == 8:
                    take([s])
                elif f != 13:
                    raise ValueError(i, v)
            elif op in (9, 10, 12, 13, 14, 15, 32, 33, 35, 36, 37):
                calc(t, s)
            elif op in (40, 41, 43):
                take([s, t])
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
                elif f in (4, 5, 6, 7, 32):
                    calc(fd + 32, z + 32)
                elif f in (0, 1, 2, 3):
                    calc(fd + 32, z + 32, t + 32)
                else:
                    raise ValueError(i, v)
            elif op in (4, 5, 20, 21):
                take([s, t])
            elif op == 1:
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
                likely = op in (20, 21) or (op == 17 and v & 0x20000)
                if likely:
                    push(i + 2, state)
                one(i + 1, state)
                push(dest(i, v), state)
                if not likely and v >> 16 != 0x1000:
                    push(i + 2, state)
            elif op == 3:
                one(i + 1, state)
                addr = int(refs[ids[k] * 4][0][1].split("_")[-1], 16) & 0xFFFFFF
                regs = {
                    0x7BB28: [4, 5],
                    0x229E4: [4],
                    0x7BC14: [4],
                    0x5841C: [4, 5],
                    0x5693C: [4, 5],
                    0x5A72C: [4, 5],
                    0x5A184: [4, 5, 6, 7],
                    0x5A630: [44, 46, 6],
                    0x47390: [4, 5, 6, 7],
                    0x49440: [4, 5, 6, 7],
                    0x59B54: [4, 5],
                    0x56A00: [4, 5, 6],
                    0x599C8: [4, 5, 6],
                    0x4C9E4: [4, 5, 6],
                    0x5A250: [44, 46, 6, 7],
                    0x5A3A8: [44, 5, 6, 7],
                }[addr]
                for j, r in enumerate(regs):
                    edges[k, j] |= state[r]
                for r in [*range(1, 16), 24, 25, *range(32, 52), 64, 65, 66]:
                    state[r] = frozenset([k * 100 + r + 2000])
                push(i + 2, state)
            elif v == 0x03E00008:
                one(i + 1, state)
            elif not (op == 0 and v & 63 == 13):
                push(i + 1, state)
        return edges

    labels = list(range(1605))
    ids = [src[i] for i in order]
    original = {i: k for k, i in enumerate(ids)}
    assert set(original) == set(range(len(b)))

    def proof(a, b):
        orig = flow(b, original)
        new = flow(a, labels)

        def swap(x, y):
            orig[x], orig[y] = orig[y], orig[x]

        # The unconditional script selector is delayed to the taken comparison.
        assert orig.pop((478, 0)) == {-1} and orig.pop((489, 0)) == {0}
        orig[489, 0] = {-1}
        assert orig[491, 0] == {478}
        orig[491, 0] = {489}
        orig[497, 0].remove(489)
        # Interchange the inputs to equality, absolute-distance sum, view origin,
        # squared distance and scaled eye height. Both zero constants are identical.
        for i in [533, 787, 791, 795, 1108, 1443]:
            swap((i, 0), (i, 1))
        swap((1028, 0), (1029, 0))
        swap((806, 1), (809, 1))
        assert orig[796, 0] == orig[804, 0] == {-1}
        # Delay copies of the successful selection and the path table index.
        orig[836, 0] = orig[865, 0]
        orig[867, 0].add(836)
        orig[895, 0] = orig.pop((916, 0))
        assert orig[919, 0] == {916}
        orig[919, 0] = {895}
        # Reuse the speed value spilled to 332(sp) at 1006.
        assert (
            orig[1006, 1] == {498, 1003}
            and orig.pop((1069, 0)) == {0}
            and orig[1070, 1] == {1069}
        )
        orig[1070, 1] = orig[1006, 1]
        assert orig[1239, 1] == {1232} and orig[1232, 0] == {1226}
        orig[1239, 1] = orig.pop((1232, 0))
        assert orig == new, [
            (k, orig[k], new[k]) for k in orig.keys() | new.keys() if orig[k] != new[k]
        ][:10]
        assert len(new) == 2064

    proof(w, b)

    def rel(i):
        rx = refs.get(i * 4, [])
        assert len(rx) <= 1
        return ":".join(rx[0]) if rx else "-"

    def target(k):
        return rel(ids[k])

    insert = {407, 836, 917, 1524}
    k = 0
    for i, old in enumerate(b):
        new = w[k]
        extra = k + 1 in insert
        if old != new or rel(i) != target(k) or extra:
            v = f"0x{w[k+1]:08X}" if extra else ""
            r = target(k + 1) if extra else ""
            yield f"game_83300,func_15056B08,0x{i*4:03X},0x{old:08X},0x{new:08X},{rel(i)},{target(k)},Restore actor steering register allocation and delay slots,{v},{r},false"
        k += 1 + extra
    assert k == 1605


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments.game_paired_ground_constructor_match import payload

    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    raw, refs = payload(Path(sys.argv[1]), "func_15056B08")
    for line in rows(raw, refs):
        print(line)
