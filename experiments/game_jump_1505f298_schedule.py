"""Recover the instruction schedule for the player jump handler from IDO.
All indices count 32-bit words. The ROM is used only by the separate replay.
"""

import hashlib, json, struct


def fields(x):
    op = x >> 26
    if op == 0:
        return (21, 16, 11)
    if op == 17:
        return (16,) if x >> 21 & 31 in (0, 2, 4, 6) else ()
    if op in (49, 57, 1):
        return (21,)
    if op == 3:
        return ()
    return (21, 16)


def put(x, s, r):
    return x & ~(31 << s) | r << s


def schedule(b):
    w = list(b)
    # Independent animation and jump-state constants.
    w[116], w[118] = b[118], b[116]
    # IDO hoists 0x82 instead of 2. Put the latter in t9 and use v0 for
    # 0x82 after the load through v0. Shift the intervening branch target.
    w[516] = put(b[516], 16, 15)
    w[572] = put(b[597], 16, 25)
    w[596] -= 1
    w[597:606] = b[598:607]
    w[606] = put(b[572], 16, 2)
    w[610] = put(b[610], 16, 2)
    w[612] = put(b[612], 16, 25)
    # Rotate the six caller-saved temporaries up to the tail-spin gate.
    rotate = {12: 25, 13: 12, 14: 13, 15: 14, 24: 15, 25: 24}
    for i in range(613, 950):
        for shift in fields(w[i]):
            r = w[i] >> shift & 31
            if r in rotate:
                w[i] = put(w[i], shift, rotate[r])
    # The branch-likely slot preloads disable_jump only on the taken path.
    # The non-taken path reads the second flag through v1 instead of a copy.
    t = w.copy()
    w[781:790] = [t[k] for k in (783, 786, 787, 781, 782, 785, 784, 788, 793)]
    w[788] += (16 << 26) + 1
    w[790] = put(t[790], 21, 3)
    w[907:910] = [t[909], t[907], t[908]]
    # Retail loads pressed buttons through t4 and tests t5 directly.
    # Hoist the 1.0 constant from the delay slot, dropping the v0 copy.
    w[950] = put(t[950], 16, 12)
    w[951] = put(put(t[951], 21, 12), 16, 12)
    w[952] = t[955]
    w[953] = put(t[952], 21, 12)
    w[954] = put(t[954], 21, 13)
    w[955] = 0
    w[965], w[966] = t[966], t[965]
    for i, s in [(970, 11), (977, 16), (980, 16), (982, 16)]:
        w[i] = put(w[i], s, {10: 16, 16: 10}[w[i] >> s & 31])
    return w


def normalize(code, refs):
    if (
        hashlib.sha256(code).hexdigest()
        != "768ca8b0629dd6a93dc9a55540189a6dd7d9ad07b12219bdcafbfb658b463d63"
    ):
        raise ValueError("unexpected jump handler words")
    if (
        hashlib.sha256(json.dumps(sorted(refs.items())).encode()).hexdigest()
        != "b50172dd8895f614c66ec1b095e89eb075b8a6e1a83babd535cb26ff9fa67398"
    ):
        raise ValueError("unexpected jump handler relocations")
    words = schedule(struct.unpack(">1137I", code))
    dr = {i - 4 if 598 * 4 <= i <= 606 * 4 else i: r for i, r in refs.items()}
    if len(dr) != len(refs):
        raise ValueError("jump relocation collision")
    return struct.pack(">1137I", *words), dr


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
                "game_83300",
                "func_1505F298",
                f"0x{i:03X}",
                "0x" + code[i : i + 4].hex().upper(),
                "0x" + dst[i : i + 4].hex().upper(),
                ref(refs, i),
                ref(dr, i),
                "Schedule player jump temporaries and preload the jump gate in the taken delay slot",
                "",
                "",
                "false",
            ]
        )
