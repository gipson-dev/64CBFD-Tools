"""Reproduce the US middle sequence handler's guarded instruction changes.

Pass the generated_50D80 event compact object (IDO -Olimit 5000). Output is
the CSV fragment for func_150265CC, without a header. No project ELF needed.

The JSON plan records retail-derived instruction pairing, register changes
and branch destinations as low halves of addresses in 0x1502xxxx. Each move
maps a destination to the original compiler instruction. The remaining 74
sites require explicit lowering below. Register groups are pairs of
[bit shift, old register, new register] and destination addresses.
The four dispatch-table offsets are relative to the owner rodata section.
This checks ledger reproducibility. Semantic review is separate.
"""

from collections import Counter
from pathlib import Path
import hashlib
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pad_generated_object import parse_object


def sha(b):
    return hashlib.sha256(b).hexdigest()


def input_object(o):
    text, x, r = parse_object(o)
    b = x["func_150265CC"]["value"]
    assert x["func_150265CC"]["size"] == 13804
    reloc = {int((i - b) // 4): v[0] for i, v in r.items() if b <= i < b + 13804}
    assert all(
        len(v) == 1 and (i - b) % 4 == 0 for i, v in r.items() if b <= i < b + 13804
    )
    assert len(reloc) == 335
    return text[b : b + 13804], reloc


def rows(compact):
    if not __debug__:
        raise RuntimeError("Run without -O to enable schedule checks")
    raw, reloc = input_object(compact)
    src = struct.unpack(">3451I", raw)

    def va(i):
        return 0x65CC + i * 4

    def ix(addr):
        return (addr - 0x65CC) // 4

    def fields(w):
        op = w >> 26
        if op == 0:
            return [21, 16, 11]
        if op == 17:
            return [16, 11, 6]
        if op == 3:
            return []
        return [21, 16]

    metadata = Path(__file__).with_suffix(".json")
    plan = json.loads(metadata.read_text())
    assert (
        sha(raw) == plan["raw"]
        and sha(repr(sorted(reloc.items())).encode()) == plan["rel"]
    )
    assert (
        sha(json.dumps(plan, separators=(",", ":")).encode())
        == "6cf993c27724937c2fa8b5c7e8aa05654d1f1c5ee7b13ec67bb2cfebb6d9f89f"
    )
    exc = set(plan["exceptions"])
    schedule = {
        i: ix(plan["moves"].get(str(va(i)), va(i)))
        for i in range(len(src))
        if va(i) not in exc
    }
    assert len(schedule) == len(set(schedule.values())) == 3377 and set(reloc) <= set(
        schedule.values()
    )
    w = {va(i): src[j] for i, j in schedule.items()}
    refs = {i: reloc[j] for i, j in schedule.items() if j in reloc}
    for (shift, old, new), positions in plan["regs"]:
        for p in positions:
            assert shift in fields(w[p]) and (w[p] >> shift) & 31 == old
            w[p] ^= (old ^ new) << shift
    for addr, dest in plan["branches"].items():
        p = int(addr)
        assert w[p] >> 26 in (1, 4, 5, 6, 7, 20, 21) and 0 <= ix(dest) < len(src)
        w[p] = w[p] & 0xFFFF0000 | ((ix(dest) - ix(p) - 1) & 65535)
    for i, v in refs.items():
        if v == ("R_MIPS_LO16", ".rodata"):
            p = va(i)
            w[p] = (w[p] & 0xFFFF0000) | {96: 100, 116: 128, 220: 272, 312: 364}[
                w[p] & 65535
            ]
    zero, at, v0, v1, a0, a1, a2, a3, t0, t1, t2, t3, t4, t5, t6, t7, t8, t9, sp = (
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        24,
        25,
        29,
    )

    def emit(p, op):
        assert p in exc and p not in w
        w[p] = op

    def imm(p, opcode, d, s, k):
        emit(p, opcode << 26 | s << 21 | d << 16 | (k & 65535))

    def move(p, d, s):
        emit(p, s << 21 | d << 11 | 37)

    def li(p, d, k):
        imm(p, 9, d, zero, k)

    def branch(p, opcode, s, t, dest):
        imm(p, opcode, t, s, ix(dest) - ix(p) - 1)

    def always(p, dest):
        branch(p, 4, zero, zero, dest)

    def nop(p):
        emit(p, 0)

    def shift(p, d, s, n, arithmetic=False):
        emit(p, s << 16 | d << 11 | n << 6 | (3 if arithmetic else 0))

    def narrow(p, q, reg, tmp, dst):
        shift(p, tmp, reg, 16)
        shift(q, dst, tmp, 16, True)

    def spill(p, q, s, r, offset, half=False):
        imm(p, 43, s, sp, offset)
        imm(q, 33 if half else 35, r, sp, offset + 2 * half)

    def floatspill(p, q, r, offset):
        imm(p, 57, 0, sp, offset)
        imm(q, 49, r, sp, offset)

    # Split packed palette argument by sign-extending the low half of the loaded word.
    narrow(0x6908, 0x6910, a0, t9, a0)
    # Track mode zero and modes outside {0,1} share a call. Hoist the zero first argument.
    branch(0x6D30, 4, v0, zero, 0x6DF0)
    move(0x6D34, a0, zero)
    shift(0x6DF4, t7, t0, 4)
    # Keep command 1C selector in v0 across the join instead of spilling a halfword.
    li(0x6F10, at, 27)
    nop(0x6F44)
    always(0x6F48, 0x9BA4)
    narrow(0x6F6C, 0x6F70, v0, a2, t6)
    move(0x6F74, a2, t6)
    nop(0x7294)
    nop(0x72A4)
    branch(0x72CC, 5, a0, zero, 0x72DC)
    # Effect 24 keeps probe success in v0, then materializes the two byte arguments.
    nop(0x7B70)
    move(0x7B98, v0, zero)
    move(0x7B9C, v0, zero)
    floatspill(0x7BB4, 0x7BC8, 18, 0xEC)
    move(0x7C20, v1, t8)
    move(0x7C28, a2, t6)
    # Signed duration and random sample lifetimes.
    imm(0x7DE0, 43, t7, sp, 0xF8)
    spill(0x7DE4, 0x7DE8, t8, a0, 0xF8, True)
    spill(0x7F8C, 0x7F94, t0, t0, 0x5B4)
    narrow(0x7FA4, 0x7FB8, t0, a2, t8)
    floatspill(0x8274, 0x82A0, 18, 0xE8)
    # Loop index and node pointer survive helper calls.
    move(0x84F8, v0, zero)
    nop(0x8504)
    imm(0x8520, 36, t9, sp, 0x54A)
    spill(0x8530, 0x8538, t9, t7, 0xE0)
    for p in [0x8564, 0x85BC]:
        imm(p, 35, v1, sp, 0x544)
    imm(0x85D0, 33, a1, v1, 28)
    branch(0x8708, 21, v0, at, 0x8740)
    li(0x870C, at, 95)
    nop(0x8720)
    # Attachment selector and 12-byte point indexing.
    for p, r in [(0x89F0, v0), (0x89F8, t9), (0x89FC, v0)]:
        imm(p, 43, r, sp, 0xF8)
    imm(0x8A04, 35, a1, sp, 0xF8)
    shift(0x8BD8, t9, v1, 2)
    shift(0x8C1C, t7, t9, 2)
    emit(0x8C20, t7 << 21 | t9 << 16 | t7 << 11 | 35)
    shift(0x8C24, t7, t7, 2)
    imm(0x8D00, 40, v0, sp, 0x40B)
    imm(0x8D18, 36, v0, sp, 0x40B)
    for p, r in [(0x8E20, t7), (0x8E24, t9)]:
        li(p, r, src[ix(p)] & 255)
    spill(0x8E90, 0x8EAC, v0, a1, 0xE4)
    # Address the same stack arrays via their bases and alternating copy registers.
    imm(0x8F9C, 9, v0, sp, 0x3AC)
    for n in range(6):
        imm(0x8FB8 + 8 * n, 43, t8 if n % 2 else at, v0, n * 4)
    nop(0x8FFC)
    imm(0x9030, 9, a3, sp, 0x338)
    move(0x903C, t9, v0)
    imm(0x9078, 43, at, a3, 0)
    imm(0x9080, 43, t9, a3, 4)
    imm(0x9090, 36, t6, t7, 0)
    # Mask the flags word after reload. Rejoin clamped argument paths.
    imm(0x95E0, 35, 16, sp, 0xE0)
    imm(0x95E8, 12, a0, 16, 255)
    nop(0x96B0)
    always(0x970C, 0x9714)
    always(0x976C, 0x9774)
    li(0x97F8, v0, 1)
    assert set(w) == {va(i) for i in range(len(src))}
    assert len(exc) == 74 and Counter(refs.values()) == Counter(reloc.values())

    def calls(r):
        return [v for i, v in sorted(r.items()) if v[0] == "R_MIPS_26"]

    assert calls(reloc) == calls(refs) and len(calls(refs)) == 183

    def fmt(x):
        return ":".join(x) if x else "-"

    rows = []
    for i, x in enumerate(src):
        p = va(i)
        y = w[p]
        if x == y and reloc.get(i) == refs.get(i):
            continue
        why = "Restore sequence register allocation"
        if p in exc:
            why = "Reconcile sequence local lowering at " + hex(0x15020000 + p)
        elif reloc.get(i) != refs.get(i):
            why = "Restore sequence relocation scheduling"
        elif refs.get(i) == ("R_MIPS_LO16", ".rodata"):
            why = "Map sequence dispatch table to owner data"
        elif schedule[i] != i:
            why = "Restore sequence instruction scheduling"
        elif y >> 26 in (1, 4, 5, 6, 7, 20, 21):
            why = "Restore sequence branch operands and displacement"
        rows.append(
            f"generated_50D80,func_150265CC,0x{i*4:X},0x{x:08X},0x{y:08X},{fmt(reloc.get(i))},{fmt(refs.get(i))},{why},,,false"
        )

    assert len(rows) == 1742
    assert (
        sha(("\n".join(rows) + "\n").encode())
        == "b1a56565e38c743bbc0c35d6902241d61a168be898d2fa670d88e5a2d5c510a9"
    )
    return rows


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(__file__).name} EVENT_COMPACT")
    for row in rows(Path(sys.argv[1])):
        print(row)
