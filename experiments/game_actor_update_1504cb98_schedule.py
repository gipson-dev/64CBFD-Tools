"""Reproduce the US state 1 actor update guards from game_77AD0.actor.compact.

Run on the postprocessed IDO -Olimit 5000 object before padding. The JSON
plan maps destination word indices to compiler indices. It also lists register
field changes, branch destinations and the compiler words not reused. Indices
are relative to func_1504CB98. The plan and local edits are retail-derived.
Reproduction checks the guard ledger. Semantic testing is separate.
"""

from pathlib import Path
import hashlib
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pad_generated_object import parse_object


def read_object(compact):
    text, symbols, relocs = parse_object(compact)
    sym = symbols["func_1504CB98"]
    start = sym["value"]
    assert sym["size"] == 18000
    old = {}
    for off, entries in relocs.items():
        if start <= off < start + 18000:
            assert len(entries) == 1 and (off - start) % 4 == 0
            old[(off - start) // 4] = entries[0]
    assert len(old) == 535
    return text[start : start + 18000], old


def local_edits():
    """Return the local instruction changes and their symbol references."""
    zero, at, v0, v1, a0, a1, a2, a3, t0, t1, t2, t3, t4, t5, t6, t7, s0 = range(17)
    t8, t9, sp = 24, 25, 29
    words = {}
    refs = {}

    def emit(i, v):
        assert i not in words and 0 <= v < 2**32
        words[i] = v

    def imm(i, op, t, s, k):
        emit(i, op << 26 | s << 21 | t << 16 | (k & 65535))

    def alu(i, op, d, s, t, shift=0):
        emit(i, s << 21 | t << 16 | d << 11 | shift << 6 | op)

    def branch(i, op, s, t, dst):
        imm(i, op, t, s, dst - i - 1)

    def high(i, t, symbol):
        imm(i, 15, t, 0, 0)
        refs[i] = ("R_MIPS_HI16", symbol)

    def low(i, op, t, s, symbol):
        imm(i, op, t, s, 0)
        refs[i] = ("R_MIPS_LO16", symbol)

    def address(i, t, symbol):
        high(i, t, symbol)
        low(i + 1, 9, t, t, symbol)

    def spill(offset, reg, stores, loads, store=43, load=35):
        for i in stores:
            imm(i, store, reg, sp, offset)
        for i in loads:
            imm(i, load, reg, sp, offset)

    for i in (1210, 1215, 1614, 1761, 1934, 1938, 2372, 2811, 2863, 3146, 3580, 4406):
        emit(i, 0)

    # Input and state gating. The retail block reloads the global at
    # different points on the two arms of the branch.
    branch(382, 21, v0, at, 885)
    high(393, t6, "D_800CC2BC")
    low(394, 35, t6, t6, "D_800CC2BC")
    high(397, at, "D_800CC2BC")
    low(400, 43, t8, at, "D_800CC2BC")
    imm(434, 9, t6, zero, 6)
    spill(0x158, v1, [665, 669], [667, 670])
    imm(762, 33, v0, t0, 0x48)
    high(787, t4, "D_800CC250")
    imm(883, 36, t4, t0, 0x4E)
    imm(884, 35, t4, a2, 0)
    imm(888, 43, t7, a2, 0)
    branch(893, 20, v0, at, 929)
    imm(894, 9, at, zero, 16)
    imm(989, 32, t5, sp, 0x197)
    imm(1024, 36, v0, t0, 0x78)
    address(1066, v1, "D_800CC284")
    branch(1121, 20, a0, zero, 1209)
    imm(1122, 36, t4, t0, 0x52)
    alu(1124, 37, v0, a0, zero)
    for i in (1126, 1129):
        alu(i, 0, t9, zero, v0, 1)
    high(1142, v1, "D_8009917C")
    branch(1209, 4, t4, zero, 1218)
    branch(1214, 4, t5, zero, 1218)

    # Heading and speed outputs use the caller's stack frame.
    spill(0x1A8, 12, [1301, 1338], [1304, 1340], 57, 49)
    alu(1307, 37, a0, s0, zero)
    imm(1309, 9, a1, sp, 0x1BC)
    imm(1310, 9, a3, sp, 0x197)
    imm(1324, 9, a2, sp, 0x1B4)
    for i in (1345, 1396):
        low(i, 9, a2, a2, "D_800CC280")
    branch(1358, 17, 8, 2, 1395)
    imm(1359, 37, t8, s0, 0x7A)
    imm(1360, 35, t3, a2, 0)
    for i in (1390, 1513):
        imm(i, 35, t7, a2, 0)
    branch(1399, 20, t6, zero, 1513)
    imm(1400, 37, t4, sp, 0x1BC)
    high(1408, t8, "D_800CC288")
    imm(1511, 37, t8, sp, 0x1BC)
    high(1594, t3, "D_800CC284")
    imm(1617, 36, t7, t0, 0x17)
    high(1629, t4, "D_800D154C")
    imm(1730, 9, t7, zero, 1)
    imm(1733, 9, t5, zero, 255)
    high(1870, a0, "D_800CC264")
    branch(1871, 4, a2, v0, 2068)
    alu(1872, 35, t1, v0, a2)
    alu(1904, 3, t3, zero, t1, 8)
    alu(1923, 37, a3, t9, zero)
    imm(1924, 12, t4, a3, 128)
    branch(2034, 20, v0, zero, 2043)
    imm(2035, 36, v0, t0, 0x3C)
    for i in (2120, 2124):
        imm(i, 36, t7, t0, 0x52)
    spill(0x1BA, t1, [2126, 2133, 2146], [2127, 2137, 2150], 40, 36)
    imm(2131, 43, v0, sp, 0x124)
    imm(2136, 35, a0, sp, 0x124)
    imm(2439, 36, v0, s0, 0x10B)
    high(2449, t3, "D_800CC280")
    branch(2450, 17, 8, 0, 2467)

    # Mask the high contact flag before converting to a zero-based index.
    spill(0x100, v1, [2602], [2608])
    spill(0xF6, t1, [2603], [2609], 41, 33)
    spill(0xFC, 14, [2605], [2610], 57, 49)
    for i, reg, source in ((2659, v0, v1), (3772, t7, v0)):
        imm(i, 9, at, zero, -129)
        j = i + 1 if i == 2659 else i + 4
        alu(j, 36, reg, source, at)
        imm(j + 1, 9, v0, reg, -1)
    branch(2835, 21, t3, at, 2865)
    imm(2836, 49, 10, s0, 24)
    branch(2995, 4, zero, zero, 2999)
    imm(2997, 9, t9, zero, 24)
    imm(2998, 43, t9, sp, 0x198)

    # The actor table has a 0x32c-byte stride. Retail multiplies the
    # index and materializes the base separately at each lookup.
    spill(0xCB, a0, [3010], [3030], 40, 36)
    spill(0xC4, 16, [3012], [3032], 57, 49)
    spill(0xC0, 18, [3014, 3049], [3033, 3066], 57, 49)
    imm(3035, 35, a1, sp, 0xD8)
    imm(3036, 9, a3, sp, 0xD8)
    branch(3045, 4, a0, zero, 3101)
    imm(3058, 9, t1, zero, 0x32C)
    alu(3060, 25, zero, t5, t1)
    address(3067, t6, "D_800CC2D0")
    alu(3070, 18, t4, zero, zero)
    address(3076, t4, "D_800CC2D0")
    high(3113, t7, "D_800CC26C")
    high(3116, t4, "D_800CC2D0")
    low(3118, 9, t4, t4, "D_800CC2D0")
    low(3128, 36, t7, t7, "D_800CC26C")
    branch(3141, 4, v1, at, 3154)
    for i in (3207, 3213):
        imm(i, 9, t4, s0, 0x184)
    spill(0x60, a3, [3217], [3369])
    imm(3241, 9, a1, s0, 0x18C)
    spill(0x60, a1, [3242], [3392])
    imm(3295, 9, t8, zero, 1)
    for i in (3318, 3585):
        imm(i, 35, t0, s0, 0x31C)
    for i in (3363, 3367, 3373):
        imm(i, 9, t8, s0, 0x184)

    # Impact heading and cooldown paths. Both outgoing paths save the
    # angle in the same otherwise unused slot before calling a helper.
    imm(3442, 12, t8, t4, 0x8000)
    branch(3443, 4, t8, zero, 3451)
    spill(0x58, a3, [3472, 3489], [])
    branch(3768, 4, t3, at, 3909)
    imm(4069, 41, t8, sp, 0x92)
    imm(4099, 41, t9, sp, 0x92)
    imm(4101, 33, t6, sp, 0x92)
    branch(4167, 4, t4, at, 4277)
    high(4168, t5, "D_800BE9B4")
    imm(4193, 35, t3, s0, 0x31C)
    spill(0x84, 0, [4210], [4211], 57, 49)
    branch(4303, 20, v1, zero, 4333)
    imm(4304, 40, zero, s0, 0xAA)
    return words, refs


def replay(data, old, plan):
    src = struct.unpack(">4500I", data)
    lowered, refs = local_edits()
    assert len(lowered) == 154 and len(refs) == 24
    schedule = {
        i: plan["moves"].get(str(i), i) for i in range(4500) if i not in lowered
    }
    assert len(schedule) == len(set(schedule.values())) == 4346
    assert sorted(set(range(4500)) - set(schedule.values())) == plan["compiler"]
    assert len(old.keys() - set(schedule.values())) == 16
    result = [lowered[i] if i in lowered else src[schedule[i]] for i in range(4500)]
    for i, j in schedule.items():
        if j in old:
            refs[i] = old[j]
    assert len(refs) == 543

    def calls(rel):
        return [v for i, v in sorted(rel.items()) if v[0] == "R_MIPS_26"]

    assert calls(old) == calls(refs) and len(calls(refs)) == 95
    seen = set()
    for (shift, a, b), sites in plan["regs"]:
        for i in sites:
            assert (
                i in schedule
                and (i, shift) not in seen
                and (result[i] >> shift) & 31 == a
            )
            seen.add((i, shift))
            result[i] ^= (a ^ b) << shift
    assert len(seen) == 3455
    for k, t in plan["branches"].items():
        i = int(k)
        assert i in schedule and i not in refs and 0 <= t < 4500
        result[i] = result[i] & 0xFFFF0000 | ((t - i - 1) & 65535)
    return src, result, refs, schedule


def fmt(r):
    return ":".join(r) if r else "-"


def ledger(data, old, plan):
    src, result, refs, schedule = replay(data, old, plan)
    rows = []
    for i, (x, y) in enumerate(zip(src, result)):
        if x == y and old.get(i) == refs.get(i):
            continue
        reason = "Restore actor update register allocation"
        if i not in schedule:
            reason = "Reconcile actor update local lowering at " + hex(
                0x1504CB98 + 4 * i
            )
        elif old.get(i) != refs.get(i):
            reason = "Restore actor update relocation scheduling"
        elif schedule[i] != i:
            reason = "Restore actor update instruction scheduling"
        elif str(i) in plan["branches"]:
            reason = "Restore actor update branch displacement"
        rows.append(
            f"game_77AD0,func_1504CB98,0x{i*4:X},0x{x:08X},0x{y:08X},{fmt(old.get(i))},{fmt(refs.get(i))},{reason},,,false"
        )
    return rows


def rows(compact):
    if not __debug__:
        raise RuntimeError("Schedule checks require Python assertions")
    data, old = read_object(compact)
    assert (
        hashlib.sha256(data).hexdigest()
        == "deb6561b1f99ff9ad4a95989dcf5ba79b32bcddfaf02118f481b2ea42b33f323"
    )
    assert (
        hashlib.sha256(repr(sorted(old.items())).encode()).hexdigest()
        == "f87fefccb3d97f063192af3b8f098c31f2fff86453079a91cb4db920435c22fe"
    )
    plan = json.loads(Path(__file__).with_suffix(".json").read_bytes())
    result = ledger(data, old, plan)
    assert len(result) == 3201
    assert (
        hashlib.sha256(("\n".join(result) + "\n").encode()).hexdigest()
        == "46903d4d51a19976eed404bba6656e444d6631ee40d5cefc699ab6d9096d88fd"
    )
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} ACTOR_COMPACT")
    for row in rows(Path(sys.argv[1])):
        print(row)
