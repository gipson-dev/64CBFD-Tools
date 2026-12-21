"""Compare unguarded steering code with retail using controlled helper responses.

The optional memory diagnostic decodes the loads and stores of this routine
and compares multisets per call interval, excluding the stack.
"""

from pathlib import Path
from unicorn import *
from unicorn.mips_const import *
import struct, sys, random

root = Path(__file__).resolve().parents[2]
rom = (root / "conker/conker.us.bin").read_bytes()
pc = 0x15160000
gold = rom[0x83FB8:0x858CC]
base = 0x800CC2D0
actor = base + 812 * 5
stack = 0x80600000


def sites(code):
    return {
        j: 0x10000000 + ((v & 0x3FFFFFF) << 2)
        for j, (v,) in enumerate(struct.iter_unpack(">I", code))
        if v >> 26 == 3
    }


def vm(code, snapshot=None, watch=False):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.mem_write(pc, code)
    r = u.reg_read
    w = u.reg_write
    w(UC_MIPS_REG_CP0_STATUS, r(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *vals):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *vals))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    locations = sites(code)
    assert list(locations.values()) == list(sites(gold).values())
    indices = dict(zip(locations, sites(gold)))
    events = []
    seen = set()
    trace = []

    def mem(u, access, address, size, value, data):
        if address >= 0x500000:
            return
        key = address - (actor & 0xFFFFFF)
        trace.append(
            (
                len(events),
                access,
                hex(key if abs(key) < 812 else address),
                size,
                (
                    value
                    if access == UC_MEM_WRITE
                    else int.from_bytes(u.mem_read(address, size), "big")
                ),
            )
        )

    def access(u, p, sz, data):
        ix = (p - pc) // 4
        prev = words[ix - 1] if ix else 0
        if prev >> 26 in (20, 21):
            same = r(UC_MIPS_REG_0 + ((prev >> 21) & 31)) == r(
                UC_MIPS_REG_0 + ((prev >> 16) & 31)
            )
            if same != (prev >> 26 == 20):
                return
        v = words[ix]
        op = v >> 26
        if op in (40, 41, 43, 57):
            addr = (
                r(UC_MIPS_REG_0 + ((v >> 21) & 31)) + ((v & 65535) ^ 32768) - 32768
            ) & 0xFFFFFF
            size = {40: 1, 41: 2, 43: 4, 57: 4}[op]
            val = r(
                (UC_MIPS_REG_F0 if op == 57 else UC_MIPS_REG_0) + ((v >> 16) & 31)
            ) & ((1 << (8 * size)) - 1)
            mem(u, UC_MEM_WRITE, addr, size, val, None)
        if op in dims:
            addr = (
                r(UC_MIPS_REG_0 + ((v >> 21) & 31)) + ((v & 65535) ^ 32768) - 32768
            ) & 0xFFFFFF
            mem(u, UC_MEM_READ, addr, dims[op], 0, None)

    dims = {32: 1, 33: 2, 35: 4, 36: 1, 37: 2, 49: 4, 53: 8}
    words = struct.unpack(">%dI" % (len(code) // 4), code)
    if watch:
        u.hook_add(UC_HOOK_CODE, access, begin=pc, end=pc + len(code) - 1)

    def hook(u, p, size, data):
        j = indices[(r(UC_MIPS_REG_RA) - pc - 8) // 4]
        seen.add(j)
        a, b, c, e = [r(UC_MIPS_REG_A0 + i) for i in range(4)]
        st = struct.unpack(">6I", read(r(UC_MIPS_REG_SP) + 16, 24))
        f = [r(UC_MIPS_REG_F12 + i) & 0xFFFFFFFF for i in (0, 2)]
        v = 0
        t = p - 0x15000000
        if t == 0x7BB28:
            log = [a, b]
            v = 0x80200000 + 256 * a + b
        elif t == 0x229E4:
            log = [a]
            v = seed % 2
        elif t == 0x7BC14:
            log = [a]
        elif t == 0x5841C:
            log = [a, b]
        elif t == 0x5693C:
            log = [a, b]
            v = int(seed % 5 != 1)
        elif t == 0x5A72C:
            log = [a, b]
            w(UC_MIPS_REG_F0, 0x42C80000)
        elif t == 0x5A184:
            log = [a, b, c]
            for loc, x in zip((e, *st[:2]), (13.25, -22.5, 4.75)):
                put(loc, "f", x)
        elif t == 0x5A630:
            log = f + [c]
            v = seed * 437 & 65535
        elif t in (0x47390, 0x49440):
            log = [b, c, e, *st]
            v = seed % 2
        elif t == 0x59B54:
            log = [a, b]
            v = seed % 128
            put(a + 0x76, "H", seed & 65535)
        elif t in (0x599C8, 0x56A00, 0x4C9E4):
            log = [a, b, c]
            v = seed % 128
        elif t == 0x5A250:
            log = f + [c, e, st[0]]
            put(e, "f", -5.25)
            put(st[0], "f", 2.5)
        elif t == 0x5A3A8:
            log = [f[0], b, c, e, st[0]]
        else:
            raise ValueError(hex(t))
        # Model the o32 caller-clobbered registers and verify actor context during paired script resolution.
        if t == 0x7BB28:
            log.append(read(0xD154C, 4).hex())
        for i in range(3, 16):
            w(UC_MIPS_REG_0 + i, 0x5A500000 + i)
        for i in (24, 25):
            w(UC_MIPS_REG_0 + i, 0x5A500000 + i)
        for i in range(2, 20):
            w(UC_MIPS_REG_F0 + i, 0x42200000 + i)
        w(UC_MIPS_REG_V0, v)
        events.append((j, log))

    for p in set(locations.values()):
        u.mem_write(p, struct.pack(">II", 0x03E00008, 0))
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
    seed = 0

    def run(k):
        nonlocal seed
        seed = k
        rand = random.Random(k)
        events.clear()
        trace.clear()
        mode = k % 18 if k % 11 else rand.randrange(18)
        u.mem_write(base & 0xFFFFFF, bytes(812 * 26))
        u.mem_write(0x120000, bytes(0x1000))
        put(0xCC264, "h", rand.choice([50, 100, 150]))
        put(0xD2104, "II", 0x80100000, 0x80100100)
        put(0x100000, "I", 0x80101000)
        put(0x100100, "B", 0 if k % 47 == 0 else 7)
        for i in range(8):
            put(0x101000 + i * 8, "hhhH", 25 * i, 2 * i, -10 * i, rand.choice([0, 100]))
        put(0xC3638, "B", int(k % 31 == 0))
        put(0xC3E78, "B", int(k % 7 != 1))
        put(0xBE9A0, "B", 3)
        put(0xBE9F0, "I", 38 if k % 3 else 0)
        put(0xD1548, "II", k, actor)
        kind = rand.choice([0x9E, 8, 22, 33, 83, 1])
        put(0xD1C90 + kind * 4, "I", 0x80110000)
        put(0x110017, "BBB", 130, 1, rand.randrange(128))
        for i in range(4):
            a = base + 812 * i
            put(a, "IB", 2, 7)
            put(a + 20, "fff", 12.25 + i, 47.5, -28.75)
            put(a + 0x2FA, "B", 1)
            put(a + 0x31C, "I", 0x80120000 + i * 256)
            put(a + 0x3C, "f", 11.0)

        def field(off, fmt, *v):
            put(actor + off, fmt, *v)

        field(0, "IB", 1 if k % 17 == 0 else 2, kind)
        field(
            0x14,
            "fff",
            rand.uniform(-120, 120),
            rand.uniform(-80, 80),
            rand.uniform(-120, 120),
        )
        field(0x28, "f", rand.choice([0, 5, -10]))
        field(0x3A, "b", rand.choice([-5, 0, 3]))
        field(0x3C, "fff", rand.choice([3, 20]), 1, rand.choice([0, 5, 30]))
        field(0x76, "HHH", rand.randrange(65536), 12, k * 437 & 65535)
        field(0xF4, "II", rand.getrandbits(20) & 0xA5251, rand.choice([0, 0x40000]))
        field(0x1D1, "B", k % 2)
        field(0x150, "f", 1.25)
        field(0x104, "B", int(k % 43 == 0))
        field(0x1A4, "hhh", 7, 0, -5)
        field(0x1E5, "BBB", 1, 12, 68)
        field(
            0x21C,
            "HBBBBBB",
            rand.randrange(65536),
            rand.randrange(5),
            0,
            0,
            rand.choice([1, 255]),
            rand.randrange(4),
            mode,
        )
        field(0x229, "BB", rand.choice([0, 255, 10]), rand.choice([0, 16]))
        field(0x22C, "HH", rand.getrandbits(8), rand.choice([0, 0, 2, 6, 65535]))
        field(0x231, "B", 5)
        field(
            0x233,
            "BBBBB",
            1,
            2,
            rand.choice([0, 3]),
            rand.choice([0, 1, 255]),
            rand.randrange(256),
        )
        field(0x23C, "B", 100)
        field(0x1F4, "f", rand.uniform(0, 10))
        field(0x2CA, "b", rand.randrange(-128, 128))
        field(0xB8, "f", rand.uniform(-180, 180))
        field(0x23A, "B", int(k % 4 == 0))
        field(
            0x23D,
            "BBBBBB",
            rand.choice([1, 255, 111]),
            rand.choice([3, 100]),
            100,
            7,
            rand.choice([0, 1]),
            1,
        )
        field(0x247, "BBBB", 5, 9, 0, 8)
        field(0x24F, "B", 1)
        field(0x25A, "BBI", rand.choice([0, 7]), 1, rand.randrange(8))
        for i in range(8):
            w(UC_MIPS_REG_S0 + i, 0x19190800 + i)
        w(UC_MIPS_REG_RA, 0x151FFFF0)
        w(UC_MIPS_REG_SP, stack)
        w(UC_MIPS_REG_A0, actor)
        if snapshot:
            snapshot(read)
        try:
            u.emu_start(pc, 0x151FFFF0, count=10000)
        except Exception:
            print(k, hex(r(UC_MIPS_REG_PC)), events)
            raise
        assert (
            r(UC_MIPS_REG_PC) == 0x151FFFF0
            and r(UC_MIPS_REG_SP) == stack
            and all(r(UC_MIPS_REG_S0 + i) == 0x19190800 + i for i in range(8))
        ), (k, hex(r(UC_MIPS_REG_PC)), hex(r(UC_MIPS_REG_SP)), events[-3:])
        return (
            events[:],
            trace[:],
            read(base, 812 * 26) + read(0x120000, 1024) + read(0xD1548, 8),
        )

    return run, seen


if __name__ == "__main__":
    count = 8192
    a, vis = vm(gold, watch=True)
    b, vis2 = vm(Path(sys.argv[1]).read_bytes(), watch=True)
    from collections import Counter

    missing = Counter()
    added = Counter()
    bad = {}
    same = 0
    writes = 0
    for k in range(count):
        x, m, xx = a(k)
        y, n, yy = b(k)
        same += Counter(m) == Counter(n)
        writes += Counter(t for t in m if t[1] == UC_MEM_WRITE) == Counter(
            t for t in n if t[1] == UC_MEM_WRITE
        )
        for counter, delta in [
            (missing, Counter(m) - Counter(n)),
            (added, Counter(n) - Counter(m)),
        ]:
            for (_, op, off, size, val), num in delta.items():
                counter[(op, off, size)] += num
        if x != y or xx != yy:
            diff = next(
                ((p, q) for p, q in zip(x, y) if p != q), [x[len(y) :], y[len(x) :]]
            )
            off = [hex(i - 812 * 5) for i, (p, q) in enumerate(zip(xx, yy)) if p != q]
            bad.setdefault(k % 18, []).append((k, diff, off[:8]))
    print(same, writes, missing.most_common(15), added.most_common(15))
    print(
        "miss",
        set(sites(gold)) - vis,
        "failed",
        sum(map(len, bad.values())),
        {i: len(v) for i, v in bad.items()},
    )
    for v in list(bad.values())[:5]:
        print(v[0])
    assert not bad and same == writes == count and len(vis) == len(vis2) == 40
