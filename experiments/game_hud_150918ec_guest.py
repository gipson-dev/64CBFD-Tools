"""Check a bound big-endian HUD function and its two linked jump tables. Pass code, case count and table file."""

from pathlib import Path
import struct, random, sys, json, hashlib
from unicorn import *
from unicorn.mips_const import *

root = Path(__file__).resolve().parents[2]
rom = (root / "conker/conker.us.bin").read_bytes()
pc = 0x150918EC
stack = 0x80600000
out = 0x80400000
gold = rom[0xBED9C:0xC0CC8]


def sites(c):
    return {
        i: 0x10000000 + ((v & 0x3FFFFFF) << 2)
        for i, (v,) in enumerate(struct.iter_unpack(">I", c))
        if v >> 26 == 3
    }


def vm(tag):
    c = Path(tag).read_bytes() if tag else gold
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    r = u.reg_read
    w = u.reg_write
    w(UC_MIPS_REG_CP0_STATUS, r(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    u.mem_write(pc, c)
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    if tag:
        u.mem_write(0x9DD4C, Path(sys.argv[3]).read_bytes())
    assert list(sites(c).values()) == list(sites(gold).values())
    ix = dict(zip(sites(c), sites(gold)))
    seen = set()
    events = []

    def hook(u, p, size, data):
        offset = (r(UC_MIPS_REG_RA) - pc - 8) // 4
        j = ix.get(offset, offset)
        if offset in ix:
            seen.add(j)
        a, b, c, e = [r(UC_MIPS_REG_A0 + i) for i in range(4)]
        args = [a, b, c, e]
        v = 0
        if p == 0x1510D0EC:
            v = 0x80000000 if k % 13 == 1 else 0x80100000 + a
        elif p == 0x150859AC:
            args = [a, b]
            v = (k + a) % 5 if b == 4 else (k + a) % 8
        elif p == 0x15042D94:
            args += list(
                struct.unpack(
                    ">II" if j == 1489 else ">I",
                    read(r(UC_MIPS_REG_SP) + 16, 8 if j == 1489 else 4),
                )
            )
        elif p == 0x15091534:
            args = [a, b, read(c, 1)[0]]
        elif p == 0x15093B58:
            args = [a, b, read(c, 66).hex(), e, read(r(UC_MIPS_REG_SP) + 16, 4).hex()]
            v = a + 16
        elif p in (0x15047D60, 0x15047C00, 0x15085DA8):
            import math

            arg = r(UC_MIPS_REG_F12) & 0xFFFFFFFF
            args = [arg]
            f = struct.unpack(">f", struct.pack(">I", arg))[0]
            if p == 0x15085DA8:
                v = int(f > 0)
        else:
            assert p in [0x1504332C, 0x150916B4]
        events.append((j, args))
        if p in (0x15091534, 0x150916B4, 0x15093B58):
            return
        for i in [*range(3, 16), 24, 25]:
            w(UC_MIPS_REG_0 + i, 0x51000000 + i)
        for i in range(20):
            w(UC_MIPS_REG_F0 + i, 0x42400000 + i)
        if p in (0x15047D60, 0x15047C00):
            w(
                UC_MIPS_REG_F0,
                struct.unpack(
                    ">I",
                    struct.pack(">f", (math.sin if p == 0x15047D60 else math.cos)(f)),
                )[0],
            )
        w(UC_MIPS_REG_V0, v)

    u.mem_write(0x15091534, rom[0xBE9E4:0xBED9C])
    radar = rom[0xC1008:0xC1D70]
    u.mem_write(0x15093B58, radar)
    for addr in set(sites(c).values()) | set(sites(radar).values()):
        if addr not in (0x15091534, 0x150916B4, 0x15093B58):
            u.mem_write(addr, struct.pack(">II", 0x03E00008, 0))
        u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
    k = 0

    def run(seed):
        nonlocal k
        k = seed
        events.clear()
        rng = random.Random(k)
        n = (k // 12) % 4 + 1
        flags = (
            rng.randrange(8192)
            if k % 3
            else [0, 2, 4, 16, 32, 128, 1024, 2048, 4096, 0x14, 0xC02, 0x1CB6][k % 12]
        )
        u.mem_write(out & 0xFFFFFF, b"\xaa" * 0x10000)
        u.mem_write(0x5FF000, bytes([k & 255]) * 4096)
        for i in range(4):
            put(0xDBFF0 + 0x9A0 * i + 0x37C, "f", (i * 41 + k) % 360)
        put(0x873B0, "I", rng.getrandbits(32))
        put(0x82FA0, "i", n - 1)
        put(0x8FD8C, "B", n)
        put(0x8FD90, "B", n)
        put(0x8FDBC, "H", k & 64)
        put(0x8FDC0, "H", flags)
        put(0x8FE1C, "f", [1.0, 0.5, 0.75, 1.25, 1.5, 0.875, 1.125][(k // 7) % 7])
        put(0xBE9F0, "I", [26, 63, 22][(k // 5) % 3])
        put(0xBEAC1, "B", int(k % 19 == 0))
        put(0xBE628, "I", 0x80120000)
        put(0x872A0, "I", 0x80130000 if k % 23 else 0)
        put(0x8FDD4, "I", 0x80140000)
        put(0xE0BD8, "I", 0x80150000)
        put(0xE0BE7, "B", 4)
        for i in range(25):
            actor = 0xCC2D0 + 812 * i
            att = 0x180000 + i * 1024
            put(actor, "I", rng.choice([1, 30, 31]))
            put(actor + 20, "fff", rng.randint(-500, 500), 0, rng.randint(-500, 500))
            put(actor + 0x31C, "I", att | 0x80000000)
            put(actor + 0x328, "B", rng.randrange(2))
            put(actor + 0x13C, "B", rng.randrange(2))
            put(actor + 0x1CA, "B", rng.randrange(3))
            put(att + 0x75, "B", rng.randrange(256))
            put(att + 0x128, "B", rng.randrange(256))
            put(att + 0x12C, "H", rng.randrange(65536))
            put(att + 0x19A, "B", rng.randrange(4))
            put(att + 0x1AE, "B", rng.randrange(6))
            if i >= 4:
                continue
            put(0x87270 + i, "B", 10 if rng.randrange(9) == 0 else i)
            top = rng.randrange(-100, 200)
            left = rng.randrange(-120, 250)
            put(0x120024 + i * 384, "ffff", top, top + 80, left, left + 128)
            put(0x13001C + i * 132, "IIBBBB", 123 + i, 201 + i, 0, 0, 0, i)
            put(0xE0AC0 + i, "B", i)
            put(0x150020 + 4 * i, "I", 990 + i)
            put(0x140046 + i * 2, "H", 130 + i)
        w(UC_MIPS_REG_F20, 0x40400000)
        for i in range(8):
            w(UC_MIPS_REG_S0 + i, 0x15200000 + i)
        w(UC_MIPS_REG_FP, 0x15200008)
        w(UC_MIPS_REG_SP, stack)
        w(UC_MIPS_REG_RA, 0x151FFFF0)
        w(UC_MIPS_REG_A0, out)
        try:
            u.emu_start(pc, 0x151FFFF0, count=150000)
        except Exception:
            print(k, tag, hex(r(UC_MIPS_REG_PC)), events[-2:])
            raise
        assert (
            r(UC_MIPS_REG_PC) == 0x151FFFF0
            and r(UC_MIPS_REG_SP) == stack
            and r(UC_MIPS_REG_F20) == 0x40400000
            and r(UC_MIPS_REG_FP) == 0x15200008
            and all(r(UC_MIPS_REG_S0 + i) == 0x15200000 + i for i in range(8))
        )
        return events[:], r(UC_MIPS_REG_V0) - out, read(out, 65536)

    return run, seen


tag = sys.argv[1]
n = int(sys.argv[2])
a, seen = vm(None)
b, seen2 = vm(tag)
bad = {}
for k in range(n):
    x, y, m = a(k)
    u, v, p = b(k)
    if x != u or y != v or m != p:
        ev = next(((i, j) for i, j in zip(x, u) if i != j), [len(x), len(u)])
        off = next((j for j, (i, l) in enumerate(zip(m, p)) if i != l), -1)
        bad.setdefault(k % 12, []).append(
            (k, ev, y, v, off, m[off : off + 8].hex(), p[off : off + 8].hex())
        )
print(
    "missing",
    set(sites(gold)) - seen,
    "failed",
    sum(map(len, bad.values())),
    {k: len(v) for k, v in bad.items()},
)
for v in bad.values():
    print(v[0])


assert not bad and len(seen) == 19
