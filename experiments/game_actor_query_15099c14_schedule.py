"""Reproduce the actor-query IDO register and stack allocation from the compact object."""

import hashlib
import struct


def rows(raw, refs):
    if (
        hashlib.sha256(raw).hexdigest()
        != "0524b967fa166c588311bd9cd6631fcf2258fdc66fe3322807767b59550ba6bf"
        or hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        != "4536ca72b566905a3fc4465cf11457dd122778286347d31a1abe39a240cee1bf"
    ):
        raise ValueError("actor query IDO code or relocation drift")
    words = struct.unpack(">1569I", raw)
    out = list(words)

    def rename(indices, mapping, fields=(21, 16, 11)):
        for i in indices:
            for shift in fields:
                reg = words[i] >> shift & 31
                out[i] ^= (reg ^ mapping.get(reg, reg)) << shift

    # Squared distances and path point packing. Only the FP operands move in 0x99.
    rename([128, 131, 132, 134], {0: 2, 2: 12}, (16, 11, 6))
    rotate = {3: 4, 4: 5, 5: 3}
    rename([255], rotate, (16,))
    rename([259, 260, 263, 267, 271, 448], rotate)
    rename([449, 450, 451, 452], rotate, (21, 16))
    # The second distance is already in v0. Fill the exit delay slot from
    # the common epilogue and branch past that same return-address reload.
    rename([596, 627, 629], {8: 3}, (16,))
    rename([625, 652, 658], {8: 3, 3: 2})
    rename([650], {3: 2}, (16,))
    out[655] += 1
    out[656] = words[1564]
    rename([797], {3: 4}, (11,))
    rename([803, 804], {3: 4, 2: 3})
    # Move the nearest-point pair and the final
    # horizontal vector and projection output locals as units.
    for i in [1255, 1259, 1269, 1271]:
        out[i] += 8
    for i in [
        1421,
        1424,
        1429,
        1430,
        1431,
        1437,
        1438,
        1454,
        1455,
        1486,
        1487,
        1494,
        1497,
        1508,
    ]:
        out[i] -= 8
    rename([1262, 1264, 1268, 1276, 1277, 1282], {3: 4, 2: 3}, (21, 16))
    rename([1278, 1283], {2: 3})
    # Schedule the actor argument in the helper call delay slot.
    out[1400], out[1401], out[1403] = words[1401], words[1403], words[1400]
    # The packed Z output uses t6. Subsequent scratch registers rotate
    # through the six caller-saved temporaries t4..t9.
    rename([1510, 1514, 1520], {25: 15, 15: 12, 4: 14}, (16,))
    rename([1512, 1513], {25: 15, 14: 24, 15: 12}, (16, 11))
    rename([1517], {12: 15}, (11,))
    rename([1522], {4: 14, 13: 24}, (21, 16))
    rename([1524], {12: 15, 13: 24})
    tail = {25: 12, 14: 13, 15: 25, 24: 14, 12: 15, 13: 24}
    rename(
        [1527, 1533, 1534, 1536, 1537, 1538, 1540, 1547, 1548, 1553, 1555],
        tail,
        (21, 16),
    )
    rename([1529, 1543, 1545, 1546, 1550], tail)
    for i, (before, after) in enumerate(zip(words, out)):
        if before == after:
            continue
        rel = refs.get(i * 4, [])
        if len(rel) > 1:
            raise ValueError("unexpected paired relocation")
        key = ":".join(rel[0]) if rel else "-"
        yield (
            f"generated_C4DC0,func_15099C14,0x{i*4:03X},0x{before:08X},0x{after:08X},"
            f"{key},{key},Restore actor query register allocation and scheduling,,,false"
        )


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments.game_paired_ground_constructor_match import payload

    import subprocess
    import tempfile
    import re

    # Keep the two IDO tables pinned even though Make reuses the linked data.
    with tempfile.TemporaryDirectory() as temp:
        table = Path(temp) / "tables"
        subprocess.run(
            [
                "mips-linux-gnu-objcopy",
                "-O",
                "binary",
                "-j",
                ".rodata",
                sys.argv[1],
                table,
            ],
            check=True,
        )
        if (
            hashlib.sha256(table.read_bytes()).hexdigest()
            != "425c2678f44ea51579331ebf742f8da42dfe1827040ef61e58170ef89bad11eb"
        ):
            raise ValueError("actor query switch targets changed")
    data = subprocess.check_output(
        ["mips-linux-gnu-readelf", "-r", sys.argv[1]], text=True
    )
    entries = re.findall(
        r"(?m)^([0-9a-f]+) +[0-9a-f]+ +R_MIPS_32 +00000000 +[.]text *$",
        data.split(".rel.rodata")[1],
    )
    if [int(v, 16) for v in entries] != list(range(0, 648, 4)):
        raise ValueError("actor query switch relocations changed")
    raw, refs = payload(Path(sys.argv[1]), "func_15099C14")
    print("\n".join(rows(raw, refs)))
