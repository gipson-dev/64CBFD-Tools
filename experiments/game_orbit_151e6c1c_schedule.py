"""Derive the menu camera schedule from the pinned compact IDO object."""

import hashlib, json, struct


def normalize(code, refs):
    if (
        hashlib.sha256(code).hexdigest()
        != "498a893a0749114ce2d8dcb8abaeb56c3c98f947cd543ae9bdb34827e661264c"
    ):
        raise ValueError("unexpected menu camera words")
    if (
        hashlib.sha256(json.dumps(sorted(refs.items())).encode()).hexdigest()
        != "30c1d8e66115f88d1728dd0813d7f59120dc4eafdec143c25ec149473edfe8c7"
    ):
        raise ValueError("unexpected menu camera relocations")
    words = list(struct.unpack(">1129I", code))
    # Swap t6 and t7 through the independent camera base and stride calculations.
    # Both are dead after the commutative addition in the branch delay slot.
    for i in range(9, 20):
        for shift in ((21, 16, 11) if words[i] >> 26 == 0 else (21, 16)):
            if words[i] >> shift & 31 in (14, 15):
                words[i] ^= 1 << shift
    order = list(range(len(words)))
    # Reload the path length before incrementing two independent sample pointers.
    order[530:533] = [532, 530, 531]
    # Sink the first actor key to the call delay slot. The intervening region
    # has only internal branches, all shifted together, and no uses of a0.
    order[999:1099] = list(range(1000, 1097)) + [1098, 1097, 999]
    assert sorted(order) == list(range(1129))
    dr = {4 * i: refs[4 * j] for i, j in enumerate(order) if 4 * j in refs}
    assert len(refs) == len(dr)
    return struct.pack(">1129I", *(words[i] for i in order)), dr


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
                "generated_20AE20",
                "func_151E6C1C",
                f"0x{i:03X}",
                "0x" + code[i : i + 4].hex().upper(),
                "0x" + dst[i : i + 4].hex().upper(),
                ref(refs, i),
                ref(dr, i),
                "Schedule menu camera base and page tables and defer the actor key to its call slot",
                "",
                "",
                "false",
            ]
        )
