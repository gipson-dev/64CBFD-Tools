"""Generate the guarded func_15065A5C CSV rows from the US IDO compact object.

Use generated_90840 with -Olimit 5000. The companion JSON maps destination
word indices to compiler indices and lists register field changes and branch
destinations. All indices are relative to the function. The 74 local edits
below handle spills, delay slots, literal materialization and equivalent
branch forms. The schedule and edits are retail-derived. Replaying them
checks reproducibility, not semantic equivalence.
"""

from pathlib import Path
import hashlib
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pad_generated_object import parse_object


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lower():
    zero, at, v0, v1, a0, a1, a2, a3, t0, t1, t2, t3, t4, t5, t6, t7, s0, s1, s2, s3 = (
        range(20)
    )
    t8, t9, sp = 24, 25, 29

    def imm(op, t, s, k):
        return op << 26 | s << 21 | t << 16 | (k & 65535)

    def load(t, off, s):
        return imm(35, t, s, off)

    def const(t, k):
        return imm(9, t, zero, k)

    def move(t, s):
        return s << 21 | t << 11 | 37

    def br(i, op, s, t, target):
        return imm(op, t, s, target - i - 1)

    reload = load(t7, 0x168, sp)
    tail = 4767
    out = {
        i: reload
        for i in (
            508,
            898,
            980,
            1189,
            2230,
            2551,
            2554,
            2560,
            2781,
            2797,
            2823,
            2991,
            3889,
            4095,
            4376,
            4744,
        )
    }
    out.update(
        {
            127: load(v1, 0x31C, s0),
            479: br(479, 20, t7, zero, tail + 1),
            961: br(961, 21, v0, at, 979),
            962: const(s3, 999),
            977: imm(41, zero, v1, 0x22E),
            1185: imm(12, t8, v0, 0xFF00),
            1200: const(a3, 255),
            1231: const(v0, 8),
            1248: br(1248, 17, 8, 0, 1258),
            1249: 0,
            1256: br(1256, 4, zero, zero, 1258),
            1260: br(1260, 5, t7, zero, 1267),
            1269: br(1269, 5, t5, zero, 1272),
            1270: 0,
            1493: br(1493, 17, 8, 1, 1520),
            1494: 0,
            1511: br(1511, 21, t5, zero, 1521),
            1518: br(1518, 4, zero, zero, 1520),
            1763: imm(43, a0, sp, 88),
            1783: load(t6, 88, sp),
            2003: imm(40, zero, s0, 0x89),
            2005: const(at, 12),
            2116: const(t5, 120),
            2119: const(t5, 120),
            2202: 0,
            2426: move(a0, s0),
            2456: br(2456, 4, t5, zero, 2520),
            2457: 0,
            2520: br(2520, 4, t9, zero, 2538),
            2553: br(2553, 20, t8, zero, tail + 1),
            2557: const(t9, 1),
            2650: const(t8, -4096),
            2686: move(a1, t0),
            2690: move(a2, t9),
            2783: br(2783, 20, t6, zero, tail + 1),
            2796: br(2796, 20, a0, at, tail + 1),
            2814: const(at, 999),
            3003: br(3003, 4, t7, zero, 3010),
            3203: move(a0, s0),
            3445: const(a1, 0x225),
            3470: move(a0, s0),
            3576: const(a1, 0xC4),
            3832: br(3832, 4, s1, zero, tail),
            4044: imm(32, v0, s0, 0x284),
            4047: 0,
            4128: br(4128, 21, t5, zero, 4375),
            4129: const(s3, 999),
            4168: imm(12, a3, s1, 255),
            4187: move(a2, zero),
            4321: br(4321, 20, t8, zero, 4375),
            4322: const(s3, 999),
            4369: load(t7, 148, sp),
            4416: imm(43, t0, sp, 132),
            4417: load(t0, 132, sp),
            4478: load(v0, 0, a1),
            4483: load(v0, 0, a1),
            4512: br(4512, 4, a3, t5, tail),
            4674: load(v1, 0x31C, s0),
        }
    )
    return out


def rows(compact):
    if not __debug__:
        raise RuntimeError("Schedule checks require Python assertions")
    text, symbols, relocs = parse_object(compact)
    symbol = symbols["func_15065A5C"]
    base = symbol["value"]
    assert symbol["size"] == 4836 * 4
    data = text[base : base + 4836 * 4]
    old = {}
    for offset, items in relocs.items():
        if base <= offset < base + len(data):
            assert len(items) == 1 and (offset - base) % 4 == 0
            old[(offset - base) // 4] = items[0]
    plan = json.loads(Path(__file__).with_suffix(".json").read_bytes())
    assert sha(data) == plan["raw"]
    assert len(old) == 424 and sha(repr(sorted(old.items())).encode()) == plan["rel"]
    src = struct.unpack(">4836I", data)
    edits = lower()
    assert len(edits) == 74
    mapping = {
        i: int(plan["moves"].get(str(i), i)) for i in range(4836) if i not in edits
    }
    assert len(set(mapping.values())) == 4762
    assert set(old) <= set(mapping.values())
    ret = {i: old[j] for i, j in mapping.items() if j in old}

    def calls(table):
        return [v for _, v in sorted(table.items()) if v[0] == "R_MIPS_26"]

    assert calls(old) == calls(ret) and len(calls(ret)) == 174
    assert ret[69] == ("R_MIPS_HI16", ".rodata") and ret[71] == (
        "R_MIPS_LO16",
        ".rodata",
    )

    def replay(words):
        result = [edits[i] if i in edits else words[mapping[i]] for i in range(4836)]
        touched = set()
        for (shift, x, y), indices in plan["regs"]:
            for i in indices:
                assert i not in edits and (i, shift) not in touched
                touched.add((i, shift))
                assert (result[i] >> shift) & 31 == x and x != y
                result[i] ^= (x ^ y) << shift
        for k, dst in plan["branches"].items():
            i = int(k)
            assert i not in edits and i not in ret and 0 <= dst < 4836
            result[i] = result[i] & 0xFFFF0000 | ((dst - i - 1) & 65535)
        return result

    raw = replay(src)
    # The preceding function contributes 48 bytes of compiler rodata.
    # Retarget the table to the existing symbol with no section addend.
    assert raw[71] == 0x8C390030
    raw[71] = 0x8C390000
    rows = []

    def fmt(v):
        return ":".join(v) if v else "-"

    for i, (a, b) in enumerate(zip(src, raw)):
        r = ret.get(i)
        if i in (69, 71):
            r = (r[0], "jtbl_80099880_game")
        if a == b and old.get(i) == r:
            continue
        reason = "Restore command register allocation"
        if i in edits:
            reason = "Reconcile command local lowering at " + hex(0x15065A5C + i * 4)
        elif i in (69, 71):
            reason = "Use the retained 66-entry command table"
        elif old.get(i) != r:
            reason = "Restore command relocation scheduling"
        elif mapping[i] != i:
            reason = "Restore command instruction scheduling"
        elif str(i) in plan["branches"]:
            reason = "Restore command branch displacement"
        rows.append(
            f"generated_90840,func_15065A5C,0x{i*4:X},0x{a:08X},0x{b:08X},{fmt(old.get(i))},{fmt(r)},{reason},,,false"
        )
    assert len(rows) == 1874

    assert (
        sha(("\n".join(rows) + "\n").encode())
        == "631d857c20eb2568129d6ee0d7380ba8ec84859a91e77b134002ff5501c47af2"
    )
    return rows


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} COMMAND_COMPACT")
    for row in rows(Path(sys.argv[1])):
        print(row)
