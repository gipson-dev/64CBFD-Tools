"""Derive the window renderer's schedule from its compact IDO object.

The schedule uses zero-based word indices. The permutation moves relocation
records with their instructions, and GPR uses follow the renamed definitions.
No ROM or final ledger is read here.
"""

import struct, json, hashlib


def order(masked=False):
    # Hoist the two setup arguments for the shadow, then restore the
    # split between the default texture and the animated variant.
    q = list(range(164))
    q.extend([187, 164, 165, 167, 168, 166, 169, 170, 171, 193, 174, 175, 172, 173])
    q.extend(range(176, 184))
    if masked:
        # Explicit byte truncation keeps both branch paths in retail order.
        q.extend([185, 184, 186, 195, 188, 189, 190, 191, 192, 196, 194])
        q.extend(range(197, 298))
        q.extend(range(299, 318))
        q.append(298)
        q.extend(range(318, 717))
        q.extend([719, 717, 718])
        q.extend(range(720, 1135))
        assert sorted(q) == list(range(1135))
        return q
    q.extend([185, 184, 186, 267, 188, 189, 190, 191, 192, 196, 194, 197, 198, 195])
    q.extend([200, 204, 253, 203, 202, 205, 206, 201])
    q.extend(range(207, 253))
    q.extend([199, 260, 254, 255, 256, 257, 258, 259])
    q.extend(range(261, 267))
    q.extend([269, 270, 271, 268])
    q.extend(range(272, 298))
    q.extend(range(299, 318))
    q.append(298)
    q.extend(range(318, 717))
    q.extend([719, 717, 718])
    q.extend(range(720, 1017))
    # Reuse the preloaded 2 on the alternate path, sink the 3.
    q.extend(range(1018, 1048))
    q.extend([1017, 1049, 1048, 1051, 1052, 1050])
    q.extend(range(1054, 1075))
    q.extend([1053, 1080, 1075, 1076, 1077, 1079, 1078])
    q.extend(range(1081, 1135))
    assert sorted(q) == list(range(1135))
    return q


def fields(x):
    op = x >> 26
    rs = x >> 21 & 31
    if op == 0:
        f = x & 63
        if f == 8:
            return [21], None
        if f == 25:
            return [21, 16], None
        if f == 18:
            return [], 11
        if f in (0, 2, 3):
            return [16], 11
        if f in (33, 35, 37, 42):
            return [21, 16], 11
    if op == 1:
        return [21], None
    if op == 3:
        return [], None
    if op in (4, 5, 20, 21, 40, 41, 43):
        return [21, 16], None
    if op in (9, 12, 13, 33, 35, 36, 37):
        return [21], 16
    if op == 15:
        return [], 16
    if op in (49, 57):
        return [21], None
    if op == 17:
        if rs in (0, 2):
            return [], 16
        if rs in (4, 6):
            return [16], None
        if rs in (8, 16, 20):
            return [], None
    raise ValueError(hex(x))


def flow(words):
    # Propagate sets of reaching definitions,
    # splitting before annulled slots and after ordinary delay slots.
    incoming = [{} for _ in words]
    incoming[0] = {r: {-r - 1} for r in range(32)}
    reads = {}
    slots = {}
    todo = [0]
    while todo:
        i = todo.pop()
        x = words[i]
        state = incoming[i].copy()
        if not state:
            continue
        sources, dest = fields(x)
        reads[i] = [state[x >> s & 31] for s in sources]
        if dest and (r := x >> dest & 31):
            state[r] = {i}
        op = x >> 26
        if i in slots:
            targets, call = slots[i]
            if call:
                for r in (*range(1, 16), 24, 25, 31):
                    state[r] = {i - 1}
        elif op == 3:
            slots[i + 1] = ([i + 2], True)
            targets = [i + 1]
        elif op == 0 and x & 63 == 8:
            slots[i + 1] = ([], False)
            targets = [i + 1]
        elif op in (1, 4, 5, 20, 21) or op == 17 and x >> 21 & 31 == 8:
            dst = i + 1 + ((x & 65535) ^ 32768) - 32768
            assert 0 <= dst < len(words)
            likely = op in (20, 21) or op == 17 and x >> 17 & 1
            always = op == 4 and x >> 16 & 1023 == 0
            slots[i + 1] = ([dst] if likely or always else [dst, i + 2], False)
            targets = [i + 1, i + 2] if likely else [i + 1]
        else:
            targets = [i + 1]
        for t in targets:
            if any(not s <= incoming[t].get(r, set()) for r, s in state.items()):
                for r, defs in state.items():
                    incoming[t][r] = incoming[t].get(r, set()) | defs
                todo.append(t)
    return reads


# Target temporary allocation by definition, indexed by output position.
# Each value is the suffix of a MIPS t-register.
ALLOC = {
    18: 1,
    39: 6,
    41: 4,
    43: 5,
    58: 9,
    69: 8,
    80: 3,
    88: 2,
    102: 4,
    157: 0,
    159: 6,
    162: 7,
    163: 8,
    165: 0,
    166: 5,
    169: 7,
    170: 6,
    171: 8,
    186: 1,
    187: 9,
    189: 7,
    190: 2,
    191: 3,
    193: 4,
    195: 8,
    196: 5,
    197: 6,
    199: 5,
    200: 7,
    216: 9,
    219: 8,
    223: 9,
    225: 9,
    227: 9,
    229: 9,
    234: 9,
    236: 9,
    239: 9,
    242: 9,
    244: 9,
    245: 9,
    249: 1,
    250: 2,
    254: 6,
    262: 3,
    263: 4,
    275: 9,
    295: 3,
    299: 4,
    303: 2,
    305: 1,
    314: 7,
    317: 2,
    318: 8,
    322: 5,
    324: 6,
    330: 2,
    331: 3,
    332: 9,
    333: 1,
    334: 3,
    335: 3,
    336: 9,
    337: 4,
    338: 5,
    345: 6,
    348: 6,
    351: 7,
    354: 8,
    357: 2,
    364: 1,
    365: 3,
    375: 4,
    389: 5,
    392: 9,
    396: 5,
    398: 5,
    400: 5,
    402: 5,
    407: 5,
    409: 5,
    412: 5,
    415: 5,
    417: 5,
    418: 5,
    422: 6,
    423: 7,
    430: 8,
    477: 1,
    478: 4,
    481: 3,
    483: 3,
    486: 9,
    488: 9,
    490: 5,
    506: 6,
    509: 7,
    513: 6,
    515: 6,
    517: 6,
    519: 6,
    524: 6,
    526: 6,
    529: 6,
    532: 6,
    534: 6,
    535: 6,
    539: 8,
    540: 2,
    544: 4,
    545: 9,
    552: 1,
    596: 5,
    604: 6,
    654: 8,
    655: 8,
    656: 3,
    657: 2,
    658: 1,
    659: 3,
    660: 3,
    661: 2,
    663: 4,
    664: 9,
    667: 5,
    684: 8,
    688: 3,
    690: 4,
    692: 2,
    694: 9,
    701: 7,
    704: 6,
    706: 8,
    707: 1,
    711: 9,
    712: 5,
    713: 7,
    714: 5,
    715: 9,
    716: 7,
    720: 3,
    721: 4,
    732: 1,
    733: 3,
    741: 9,
    743: 4,
    745: 2,
    747: 9,
    750: 9,
    751: 5,
    756: 8,
    759: 1,
    763: 7,
    765: 6,
    771: 3,
    791: 1,
    792: 3,
    799: 2,
    815: 7,
    818: 6,
    820: 8,
    829: 4,
    830: 9,
    832: 2,
    837: 5,
    838: 7,
    846: 6,
    847: 1,
    850: 8,
    852: 8,
    853: 4,
    854: 2,
    857: 3,
    859: 3,
    871: 9,
    872: 7,
    874: 5,
    881: 6,
    882: 8,
    901: 1,
    905: 3,
    906: 4,
    953: 2,
    954: 9,
    998: 5,
    999: 5,
    1013: 8,
    1014: 8,
    1027: 6,
    1043: 3,
    1046: 4,
    1047: 3,
    1048: 2,
    1049: 4,
    1050: 9,
    1052: 2,
    1053: 5,
    1054: 6,
    1056: 7,
    1067: 8,
    1068: 1,
    1074: 9,
    1088: 7,
    1089: 8,
    1100: 2,
    1101: 1,
    1102: 4,
    1103: 2,
    1104: 2,
    1105: 1,
    1107: 9,
    1108: 5,
    1120: 6,
    1126: 8,
    1127: 3,
}


# Destination temporary indices for the byte-masked fade profile.
MASKED_ALLOC = {
    18:1, 39:6, 41:4, 43:5, 58:9, 69:8, 80:3, 88:2, 102:4, 157:0, 159:6, 162:7, 163:8,
    165:0, 166:5, 169:7, 170:6, 171:8, 186:1, 187:9, 189:7, 190:2, 191:3, 193:4, 195:8,
    196:5, 197:6, 199:5, 200:7, 216:9, 219:8, 223:9, 225:9, 227:9, 229:9, 234:9, 236:9,
    239:9, 242:9, 244:9, 245:9, 249:1, 250:2, 254:6, 262:3, 263:4, 275:9, 295:3, 299:4,
    303:2, 305:1, 314:7, 317:2, 318:8, 322:5, 324:6, 330:2, 331:3, 332:9, 333:1, 334:3,
    335:3, 336:9, 337:4, 338:5, 345:6, 348:6, 351:7, 354:8, 357:2, 364:1, 365:3, 375:4,
    422:6, 423:7, 430:8, 431:2, 477:1, 478:4, 481:3, 483:3, 506:6, 509:7, 513:6, 515:6,
    517:6, 519:6, 524:6, 526:6, 529:6, 532:6, 534:6, 535:6, 539:8, 540:2, 544:4, 552:1,
    553:3, 597:7, 604:6, 654:8, 655:8, 656:3, 657:2, 658:1, 659:3, 660:3, 661:2, 663:4,
    664:9, 667:5, 684:8, 686:1, 688:3, 690:4, 692:2, 694:9, 696:5, 700:2, 701:7, 704:6,
    706:8, 707:1, 711:9, 712:5, 714:5, 715:9, 717:8, 719:6, 720:3, 728:8, 729:6, 733:3,
    741:9, 743:4, 745:2, 747:9, 750:9, 751:5, 756:8, 759:1, 763:7, 765:6, 771:3, 784:9,
    791:1, 792:3, 815:7, 818:6, 820:8, 829:4, 830:9, 832:2, 837:5, 838:7, 846:6, 847:1,
    850:8, 852:8, 853:4, 854:2, 857:3, 859:3, 871:9, 872:7, 874:5, 901:1, 905:3, 906:4,
    953:2, 954:9, 998:5, 999:5, 1043:3, 1046:4, 1047:3, 1048:2, 1049:4, 1050:9, 1052:2,
    1053:5, 1054:6, 1056:7, 1067:8, 1068:1, 1074:9, 1088:7, 1089:8, 1100:2, 1101:1,
    1102:4, 1103:2, 1104:2, 1105:1, 1107:9, 1108:5, 1119:7, 1120:6, 1126:8, 1127:3,
}


def schedule(b, masked=False):
    q = order(masked)
    temps = (*range(8, 16), 24, 25)
    uses = flow(b)
    if masked:
        assert b[822] == 0x258C2 and b[901] == 0x316F0001
    else:
        assert b[822] == 0x240C2 and b[901] == 0x310D0001
    assert uses[901] == [{822}] and uses[822] == [{819}]
    assert [i for i, v in uses.items() if any(822 in s for s in v)] == [901]
    renamed = {q[i]: temps[t] for i, t in (MASKED_ALLOC if masked else ALLOC).items()}

    def put(x, s, r):
        return x & ~(31 << s) | r << s

    out = []
    for i, j in enumerate(q):
        x = b[j]
        if i == 822:
            out.append(0)
            continue
        src, dest = fields(x)
        if j in renamed:
            x = put(x, dest, renamed[j])
        for k, s in enumerate(src):
            r = x >> s & 31
            if j in uses:
                producers = uses[j][k]
                choices = {renamed.get(p, r) for p in producers}
                assert len(choices) == 1, (i, choices)
                x = put(x, s, choices.pop())
            elif s == 16 and i in (310, 329, 770):
                x = put(x, s, {310: 12, 329: 24, 770: 9}[i])
        # The other-mode OR consumes the same two loads in reverse order.
        if i == 190:
            x = put(put(x, 21, x >> 16 & 31), 16, x >> 21 & 31)
        if not masked and i in (198, 205, 266, 1072):
            x += {198: 1, 205: 1, 266: -1, 1072: 1}[i]
        # Fold (flags >> 3) & 1 into a direct mask for the zero test.
        if i == 901:
            x = put(x, 21, b[822] >> 16 & 31)
            x = (x & ~65535) | ((x & 65535) << (b[822] >> 6 & 31))
        out.append(x)
    new = flow(out)
    assert set(uses) == {q[i] for i in new}
    for i, edges in new.items():
        expected = uses[q[i]]
        if i == 190:
            expected = expected[::-1]
        if i == 822:
            expected = [{-1}]
        if i == 901:
            expected = uses[822]
        assert [{q[k] if k >= 0 else k for k in edge} for edge in edges] == expected, i
    return out


def normalize(code, refs):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    masked = hashlib.sha256(code).hexdigest() == "e3615833f9213609656b2691eee4735b5bbe8a124ef81a28ee925ed89d555a52"
    if not masked and (
        hashlib.sha256(code).hexdigest()
        != "6869b9390da9f786578673e8eeb045f5326547ce5cd5bf640207a5cd3e3e102e"
    ):
        raise ValueError("unexpected compact dialogue renderer")
    if (
        hashlib.sha256(json.dumps(sorted(refs.items())).encode()).hexdigest()
        != ("beb8d8bd82cb36d0997bf69a5ea5ad64da3e1c80fc0b54cc9f313bc8e6f5c556"
            if masked else "5ae738eb43e45b47799b26a7bc0233fd9ba3e94f69e45a8399c8eb41ff19f707")
    ):
        raise ValueError("unexpected dialogue renderer relocations")
    words = schedule(struct.unpack(">1135I", code), masked)
    return struct.pack(">1135I", *words), {
        4 * i: refs[4 * j] for i, j in enumerate(order(masked)) if 4 * j in refs
    }


def guard_rows(code, refs):
    """Return only the changed words and moved bindings for the production padder."""
    dst, dr = normalize(code, refs)

    def ref(r, i):
        return ":".join(r[i][0]) if i in r else "-"

    for i in range(0, len(code), 4):
        if code[i : i + 4] == dst[i : i + 4] and refs.get(i) == dr.get(i):
            continue
        yield ",".join(
            [
                "generated_197C20",
                "func_1516B6BC",
                f"0x{i:03X}",
                "0x" + code[i : i + 4].hex().upper(),
                "0x" + dst[i : i + 4].hex().upper(),
                ref(refs, i),
                ref(dr, i),
                "Schedule dialogue window temporaries and fold the pointer style bit test",
                "",
                "",
                "false",
            ]
        )
