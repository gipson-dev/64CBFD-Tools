"""Replay the retail camera and a bound IDO binary with controlled helper responses."""

from pathlib import Path
import struct, sys, random, math
from unicorn import *
from unicorn.mips_const import *

c = Path(__file__).resolve().parents[2] / "conker"

rom = (c / "conker.us.bin").read_bytes()
pc = 0x15120158
slot = rom[0x14D608:0x14E940]
cam, actor, view, stick, aux, stack = range(0x80200000, 0x80260000, 65536)


def cases():
    r = random.Random(2164)
    for i in range(2048):
        typ = r.choice(
            [
                0,
                2,
                3,
                9,
                10,
                13,
                15,
                18,
                19,
                21,
                26,
                38,
                42,
                52,
                55,
                56,
                57,
                58,
                59,
                110,
            ]
        )
        a = bytearray(0xA00)

        def put(k, fmt, *v):
            struct.pack_into(">" + fmt, a, k, *v)

        for k in [
            0x18C,
            0x190,
            0x194,
            0x198,
            0x348,
            0x354,
            0x35C,
            0x374,
            0x37C,
            0x604,
            0x7B4,
            0x8B4,
            *range(0x2BC, 0x310, 4),
            *range(0x740, 0x78C, 4),
            0x79C,
            0x7A0,
        ]:
            put(k, "f", r.uniform(-250, 250))
        put(0x84, "I", r.choice([0, 0x200000]))
        put(0x13C, "I", 100)
        put(0x23C, "BBB", r.randrange(2), 71, typ)
        put(0x36C, "I", stick)
        put(0x3D0, "II", actor, view)
        put(0x3E8, "B", r.randrange(2))
        put(0x5F0, "I", r.choice([0, 2, 64]))
        put(0x600, "B", r.randrange(2))
        put(0x73C, "h", r.choice([0, 1, 1, 2, 2, 2, 2, 3, 3]))
        put(0x78C, "BBb", r.randrange(2), r.randrange(2), r.choice([-1, 1]))
        put(0x7A4, "I", r.choice([0, 0, 1, 2]))
        put(0x84A, "hB", r.choice([0, 0, 1, 10, 60]), r.randrange(2))
        yield bytes(a), r.choice([66, 0]), r.randrange(1, 4), r.randrange(2), r.choice(
            [0, 1]
        ), r.choice([0, 10, 70]), struct.pack(
            ">Hbb", r.choice([0, 8192]), r.randrange(-80, 81), r.randrange(-80, 81)
        )


def vm(code):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(pc, code)
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    def asfloat(n):
        return struct.unpack(">f", struct.pack(">I", n & 0xFFFFFFFF))[0]

    def bits(v):
        return struct.unpack(">I", struct.pack(">f", v))[0]

    visited = set()
    events = []

    def hook(u, p, n, data):
        visited.add((u.reg_read(UC_MIPS_REG_RA) - pc - 8) // 4)
        args = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        f, g = [u.reg_read(UC_MIPS_REG_F12 + i) for i in (0, 2)]

        def extra(k):
            return list(
                struct.unpack(">%dI" % k, read(u.reg_read(UC_MIPS_REG_SP) + 16, k * 4))
            )

        if p == 0x1510E7A4:
            put(args[2], "f", 123.25)
            put(args[3], "f", ground)
            args[2] = 0
            args += extra(10)
        elif p == 0x1506160C:
            args += extra(1)
        elif p in (0x15047C00, 0x15047D60):
            args = [f]
            u.reg_write(
                UC_MIPS_REG_F0,
                bits((math.cos if p == 0x15047C00 else math.sin)(asfloat(f))),
            )
        elif p == 0x15048A70:
            args = [f, g]
            u.reg_write(UC_MIPS_REG_F0, bits(-delta))
        elif p in (0x15049688, 0x150495B0):
            args += extra(2)
            put(args[0], "I", args[1])
            put(args[2], "f", 1.25)
        elif p == 0x151C9BA0:
            args = args[:2]
        elif p == 0x150491EC:
            args = args[:3]
        else:
            args = args[:1]
        events.append((p, *args))
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    for (x,) in struct.iter_unpack(">I", code):
        if x >> 26 == 3:
            p = 0x10000000 | ((x & 0x3FFFFFF) << 2)
            if not hasattr(hook, "seen"):
                hook.seen = set()
            if p not in hook.seen:
                u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
                hook.seen.add(p)
    put(actor + 0x40, "f", 122.5)
    put(actor + 0x7A, "H", 53432)
    put(actor + 0x180, "f", 91)
    put(actor + 0x31C, "I", aux)
    put(aux + 0x1A2, "H", 0xC012)
    ground = delta = 0

    def run(case):
        nonlocal ground, delta
        a, m, t, b, ground, delta, s = case
        events.clear()
        u.mem_write(cam & 0xFFFFFF, a)
        u.mem_write(stick & 0xFFFFFF, s)
        u.mem_write(view & 0xFFFFFF, bytes(512))
        put(view + 18, "h", -32000)
        put(0x800D1940, "B", m)
        put(0x800BE9E4, "i", t)
        put(0x800BE616, "B", b)
        u.reg_write(UC_MIPS_REG_SP, stack)
        u.reg_write(UC_MIPS_REG_RA, 0x151FFFF0)
        u.reg_write(UC_MIPS_REG_A0, cam)
        u.emu_start(pc, 0x151FFFF0, count=5000)
        assert u.reg_read(UC_MIPS_REG_PC) == 0x151FFFF0
        return events.copy(), read(cam, len(a)) + read(view, 512) + read(stick, 4)

    return run, visited


if __name__ == "__main__":
    a, v = vm(slot)
    b, w = vm(Path(sys.argv[1]).read_bytes())
    for i, case in enumerate(cases()):
        x, y = a(case)
        z, t = b(case)
        if x != z or y != t:
            print(
                i,
                case[0][0x23E],
                case[0][0x73D],
                [(s, h) for s, h in zip(x, z) if s != h][:2],
                [hex(j) for j, (s, h) in enumerate(zip(y, t)) if s != h][:20],
            )
            sys.exit(1)
    assert len(v) == len(w) == 37
    print(i + 1, len(v), len(w))
