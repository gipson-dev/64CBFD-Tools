"""Compare a bound billboard binary to the US slot. Arguments are binary path and case count."""

import struct, random, math, sys
from pathlib import Path
from unicorn import *
from unicorn.mips_const import *

c = Path(__file__).resolve().parents[2] / "conker"

rom = (c / "conker.us.bin").read_bytes()
pc = 0x1517BBAC
slot = rom[0x1A905C:0x1AA474]
base, verts, stack = 0x80200000, 0x80300000, 0x80600000


def s(x):
    return x - (1 << 32) if x >= 1 << 31 else x


coverage = set()


def vm(code):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_write(pc, code)
    u.mem_write(0x150AD9A0, rom[0xDAE50:0xDAED0])
    u.mem_write(0x15047C00, rom[0x750B0:0x753B0])
    u.mem_write(0x10026530, rom[0x26530:0x26540])
    u.mem_write(0x1517B500, rom[0x1A89B0:0x1A905C])
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    def bits(v):
        return struct.unpack(">I", struct.pack(">f", v))[0]

    visited = set()
    events = []

    def hook(u, p, n, data):
        ra = u.reg_read(UC_MIPS_REG_RA)
        if not pc <= ra < pc + len(code):
            if p == 0x151EF610:
                v = rng.randrange(65536)
                events.append((p, v))
                u.reg_write(UC_MIPS_REG_V0, v)
                u.reg_write(UC_MIPS_REG_PC, ra)
            return
        visited.add((ra - pc - 8) // 4)
        a = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]

        def extra(k):
            return list(
                struct.unpack(">%dI" % k, read(u.reg_read(UC_MIPS_REG_SP) + 16, k * 4))
            )

        v = 0
        if p == 0x1517B89C:
            events.append((p, *a[:2]))
            return
        if p == 0x10003C40:
            v = 0 if idx % 19 == 0 else verts
        elif p == 0x150AD9A0:
            events.append((p, *a[:3]))
            return
        elif p == 0x10003C6C:
            a += extra(1)
            if not (idx % 7 == a[1]):
                v = 0x80400000 + 0x2000 * len(events)
        elif p == 0x10004074:
            a = a[:1]
        elif p == 0x100043B4:
            a = a[:2]
        elif p == 0x15170500:
            a += extra(3)
        elif p == 0x151EF610:
            a = []
            v = rng.randrange(65536)
        elif p in [0x15047C00, 0x15047D60]:
            a = [u.reg_read(UC_MIPS_REG_F12)]
            events.append((p, *a))
            return
            v = bits((math.cos if p == 0x15047C00 else math.sin)(f))
            u.reg_write(UC_MIPS_REG_F0, v)
        elif p in callbacks:
            assert stack - 256 < a[2] < stack
            events.append((p, a[0], a[1], struct.unpack(">I", read(a[2], 4))[0], a[3]))
            coverage.add(p)
            return
        elif p == 0x151FF000:
            u.mem_write(a[1] & 0xFFFFFF, read(a[0], 6))
            put(a[3], "B", 79)
            assert stack - 256 < a[2] < stack
            frame = struct.unpack(">I", read(a[2], 4))[0]
            put(a[2], "I", 512)
            a[2] = frame
            v = int(idx % 3 == 0)
        else:
            assert p == 0x10004514
        events.append((p, *a, v))
        u.reg_write(UC_MIPS_REG_V0, int(v))
        u.reg_write(UC_MIPS_REG_PC, ra)

    callbacks = {0x1517B500, 0x1517B6E8, 0x1517B7A8, 0x1517B7F8}
    for p in (
        callbacks
        | {
            0x10000000 | ((x & 0x3FFFFFF) << 2)
            for x, in struct.iter_unpack(">I", slot)
            if x >> 26 == 3
        }
        | {0x151FF000}
    ):
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
    idx = 0
    rng = None

    def run(i):
        nonlocal idx, rng
        idx = i
        rng = random.Random(i + 2165)
        events.clear()
        u.mem_write(0xDD470, bytes(0x900))
        u.mem_write(verts & 0xFFFFFF, b"\xcd" * 1024)
        n = rng.randrange(1, 14)
        angle = rng.choice(
            [0, 45, 46, 90, 134, 135, 180, 210, 225, 230, 270, 314, 315, 359]
        )
        radius = rng.choice([1500, 250, 48, 700])
        point = [rng.randrange(-60, 61) for _ in range(3)]
        view = [rng.randrange(-200, 201) for _ in range(3)]
        sort = int(not (45 < angle < 135 or 225 < angle < 315))
        put(0x8CEB4, "I", sort if i % 3 else 1 - sort)

        put(0xBE9C0, "B", i % 2)
        put(0xBEAC0, "B", i % 5 == 0)
        put(0xBE9E4, "i", rng.randrange(1, 4))
        put(0xDD470, "hhh", 1, 0, 1)
        put(0xDDD0C, "I", rng.randrange(1, 14))
        put(0xDDD18, "I", base)
        put(0xDDD20, "I", n)
        put(0xDDC04, "II", rng.randrange(32768), rng.randrange(32768))
        for j in range(15):
            put(0xDDC80 + j, "B", rng.randrange(5))
            put(0xDDB80 + j * 4, "hh", j * 40 + 7, j * 20 + 50)
            put(0xDDBC0 + j, "B", rng.randrange(2))
            put(0xDDBD0 + j, "B", rng.randrange(1, 15))
            put(0xDDBE0 + j, "B", j + 3)
            put(0xDDBF0 + j, "B", j + 5)
            put(0xDDC10 + j, "B", rng.randrange(16))
            put(0xDDC90 + 8 * j, "4h", *[rng.randrange(-10, 4048) for _ in range(4)])
            put(
                0xDDA90 + 16 * j,
                "III B",
                rng.choice([0, 12345, 12346]),
                1024,
                0,
                rng.randrange(2),
            )
            if rng.randrange(3) == 1:
                put(0xDD478 + 104 * j, "I", 0x804FF000)
        pts = []
        for j in range(n):
            k = rng.choice([20, 120, 500, 2000])
            pts.append(
                [
                    *[rng.randrange(-k, k + 1) for _ in range(3)],
                    rng.randrange(15) | 0x60,
                    rng.randrange(60),
                    rng.randrange(2),
                    0,
                    rng.randrange(8),
                    rng.choice([0, 33, 34, 35]),
                    rng.randrange(1, 32),
                    rng.randrange(1, 50),
                ]
            )
        if i % 3:
            pts.sort(key=lambda a: a[sort * 2])
        else:
            rng.shuffle(pts)
        for j, row in enumerate(pts):
            put(base + 14 * j, "hhh6Bbb", *row)
        for j, v in enumerate(point + [radius]):
            u.reg_write(UC_MIPS_REG_A0 + j, v & 0xFFFFFFFF)
        put(stack + 16, "fiii", angle, *view)
        u.reg_write(UC_MIPS_REG_SP, stack)
        u.reg_write(UC_MIPS_REG_RA, 0x151FFFF0)
        try:
            u.emu_start(pc, 0x151FFFF0, count=100000)
        except Exception:
            print(i, hex(u.reg_read(UC_MIPS_REG_PC)), events[-2:])
            raise
        assert u.reg_read(UC_MIPS_REG_PC) == 0x151FFFF0
        return events.copy(), read(0xDD470, 0x900) + read(base, n * 14) + read(
            verts, 1024
        ) + read(0x8CEB4, 4)

    return run, visited


if __name__ == "__main__":
    a, v = vm(slot)
    b, w = vm(Path(sys.argv[1]).read_bytes())
    for i in range(int(sys.argv[2])):
        x, y = a(i)
        z, t = b(i)
        if x != z or y != t:
            print(
                i,
                len(x),
                len(z),
                [(s, h) for s, h in zip(x, z) if s != h][:2],
                [(hex(j), s, h) for j, (s, h) in enumerate(zip(y, t)) if s != h][:12],
            )
            sys.exit(1)
    assert len(coverage) == 4
    assert len(v) == len(w) == 20
    print(i + 1, len(v), len(w), [hex(x) for x in sorted(coverage)])
