"""Derive the camera schedule from the IDO payload without using a retail image."""

import struct, hashlib


def pos(i):
    return i - (i >= 981) - (i >= 1171)


def rows(raw, refs):
    if (
        hashlib.sha256(raw).hexdigest()
        != "7fe1fe0834180c8ad32fde78aeb57394c73efc0022de1c53f790d9da15d5c7e5"
        or hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        != "45d3e4baa67ee6af30b4c0cd755f9a157ee628c15017408b7c8a0787aca77b2a"
    ):
        raise ValueError("camera IDO payload or relocation drift")
    w = struct.unpack(">1228I", raw)
    stack = {0x50: 0x54, 0x84: 0x80, 0x6C: 0x64, 0x8C: 0x88, 0x70: 0x68, 0x68: 0x70}
    cycle = [10, 11, 12, 13, 14, 15, 24, 25]
    targets = {
        pos(i): i for i in range(1230) if i not in (978, 979, 980, 1168, 1169, 1170)
    }
    assert w[978:980] == (0x10000069, 0x8FA80050)
    assert w[1167:1169] == (0x10000018, 0x8FA80050)
    assert w[1192] == 0x8E0203D4
    for j, a in enumerate(w):
        extra = None
        original = a
        note = "Restore camera register allocation and spill slots"
        if j in (978, 1167):
            a = w[j + 1] + 4
            note = "Reload camera state before the unconditional branch"
        elif j in (979, 1168):
            a = w[j - 1] + int(j == 1168)
            extra = 0 if j == 979 else w[1192]
            note = (
                "Restore idle delay slot"
                if j == 979
                else "Preload the view in the branch delay slot and skip the shared load"
            )
        else:
            i = targets[j]
            op = a >> 26
            if op in [1, 4, 5, 6, 7, 20, 21, 22, 23] or (
                op == 17 and (a >> 21 & 31) == 8
            ):
                target = j + 1 + struct.unpack(">h", struct.pack(">H", a & 65535))[0]
                a = a & 0xFFFF0000 | ((targets[target] - i - 1) & 65535)
                note = "Restore camera branch registers and displacement"
            if op in [35, 43, 49, 57] and (a >> 21 & 31) == 29:
                a = a & 0xFFFF0000 | stack.get(a & 65535, a & 65535)
            if i >= 284:
                fields = (
                    [21, 16, 11]
                    if op == 0
                    else (
                        [16]
                        if op == 17 and a >> 21 & 31 in (0, 4)
                        else (
                            []
                            if op in [3, 17]
                            else [21] if op in [1, 49, 57] else [21, 16]
                        )
                    )
                )
                for h in fields:
                    r = a >> h & 31
                    if r in cycle:
                        a = (a & ~(31 << h)) | (cycle[(cycle.index(r) + 1) % 8] << h)
            if i in [600, 613, 614, 618]:
                h = {600: 11, 613: 6, 614: 11, 618: 16}[i]
                assert (a >> h & 31) == 2
                a &= ~(31 << h)
        if a == original and extra is None:
            continue
        ref = refs.get(j * 4, [])
        assert len(ref) <= 1 and not (ref and extra is not None)
        r = ":".join(ref[0]) if ref else "-"
        yield ",".join(
            [
                "generated_14D110",
                "func_15120158",
                f"0x{j*4:03X}",
                f"0x{original:08X}",
                f"0x{a:08X}",
                r,
                r,
                note,
                "" if extra is None else f"0x{extra:08X}",
                "" if extra is None else "-",
                "false",
            ]
        )


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments.game_paired_ground_constructor_match import payload

    raw, refs = payload(Path(sys.argv[1]), "func_15120158")
    print("\n".join(rows(raw, refs)))
