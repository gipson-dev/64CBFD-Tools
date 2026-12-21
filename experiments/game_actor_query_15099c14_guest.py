"""Replay an unguarded big-endian actor query binary against the US image with controlled helper responses."""

from pathlib import Path
from unicorn import *
from unicorn.mips_const import *
import struct, sys, random, hashlib

root = Path(__file__).resolve().parents[2]
rom = (root / "conker/conker.us.bin").read_bytes()
pc = 0x15099C14
gold = rom[0xC70C4:0xC8950]
stack = 0x80600000
actor = 0x800CC2D0 + 812
other = actor + 812
obj = 0x80110000
args = 0x80120000
pack = lambda fmt, *v: struct.pack(">" + fmt, *v)


def vm(code, snapshot=None, capture=None):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.mem_write(pc, code)
    r = u.reg_read
    w = u.reg_write
    w(UC_MIPS_REG_CP0_STATUS, r(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, pack(fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    def hook(u, p, size, data):
        j = (r(UC_MIPS_REG_RA) - pc - 8) // 4
        visited.add(j)
        t = p - 0x15000000
        a, b, c, e = [r(UC_MIPS_REG_A0 + i) for i in range(4)]
        sp = r(UC_MIPS_REG_SP)
        st = struct.unpack(">11I", read(sp + 16, 44))
        f = [r(UC_MIPS_REG_F12 + i) & 0xFFFFFFFF for i in (0, 2)]
        v = seed + 1
        log = []
        if t == 0x5EEF4:
            v = (
                (0 if absent else actor)
                if j == 13
                else (0 if cmd in [0x9A, 0xCB] and seed == 0 else other)
            )
            log = [a]
        elif t == 0x86CBC:
            log = [a]
            for loc, y in zip((b, c, e), (a * 222.5, 3.5, -105.0)):
                put(loc, "f", y)
            v = int((seed + a) % 4 != 0)
        elif t == 0x5A630:
            log = f + [c]
            v = seed * 5437 & 65535
        elif t == 0x144BC8:
            log = f[:1]
            angle = struct.unpack(">f", pack("I", f[0]))[0] % 360
            w(UC_MIPS_REG_F0, struct.unpack(">I", pack("f", angle))[0])
        elif t == 0x86098:
            log = f + [
                c,
                e,
                st[0],
                read(st[1], e or 1).hex(),
                read(st[2], 1).hex(),
                int(st[1] == st[2]),
            ]
            v = 255 if seed % 3 == 0 else 2
        elif t == 0x86364:
            log = [a, b, c, read(e, b).hex(), read(st[0], 1).hex()]
            if seed % 2:
                put(0x87298, "B", 4)
        elif t == 0x86D48:
            log = [a]
            v = 255 if a % 3 == 0 else a & 7
        elif t == 0xAC9C0:
            log = f + [c, e, *st[:4], *st[8:]]
            for i, addr in enumerate(st[4:8]):
                put(addr, "f", float(1000 if seed % 2 else 1) + i)
            v = seed % 3
        elif t == 0x86D94:
            log = f + [c, e, st[0]]
            w(UC_MIPS_REG_F0, 0x3F800000 if seed % 4 == 1 else 0)
        elif t == 0xA3194:
            log = [a, b, c, e, st[0]]
            v = obj + 104 if seed % 2 else 0
        elif t == 0x3195C:
            log = [a, b, c]
            v = obj if seed % 2 else 0
        elif t == 0x5A184:
            log = [a, b, c]
            for addr, x in zip([e, *st[:2]], [12.5, -19.25, 23.5]):
                put(addr, "f", x)
        elif t == 0x85DA8:
            log = f[:1]
        elif t in (0x83E0C, 0x84000, 0x85420):
            log = [a]
        elif t == 0x859AC:
            log = [a, b]
        elif t == 0xA2AEC:
            log = [a, b, c]
            v = 0xFFFFFFFF if seed % 2 else 4
        else:
            assert t in [0x1E564C, 0x1E565C]
        events.append((j, log))
        w(UC_MIPS_REG_V0, v)

    for (x,) in struct.iter_unpack(">I", gold):
        if x >> 26 == 3:
            p = 0x10000000 + ((x & 0x3FFFFFF) << 2)
            if bytes(u.mem_read(p, 4)) == bytes(4):
                u.mem_write(p, pack("II", 0x03E00008, 0))
                u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
    visited = set()
    events = []

    def run(case):
        nonlocal seed, cmd, absent
        cmd, seed, absent = case
        events.clear()
        rand = random.Random(seed)
        u.mem_write(0xCC2D0, rand.randbytes(812 * 4))
        u.mem_write(obj & 0xFFFFFF, rand.randbytes(512))
        put(
            actor + 0x31C,
            "I",
            0 if cmd in [0xD3, 0xD4, 0xDD, 0xDF] and seed == 128 else obj,
        )
        put(obj + 0x75, "B", seed & 255)
        put(actor, "I", [8, 39, 3][seed % 3])
        for base in [actor, other]:
            for off in [20, 24, 28, 32, 40, 60, 64, 72, 0x118, 0x150, 0x180, 0x1CC]:
                put(
                    base + off,
                    "f",
                    rand.uniform(-2000, 2000) if off != 0x118 or seed % 2 else -10000,
                )
        for off in [0x65, 0x104, 0x10A, 0x13C, 0x13D, 0x13F, 0x275, 0xA9, 0xAD]:
            put(actor + off, "B", seed % 3 + (128 if off == 0x10A and seed % 2 else 0))
        put(actor + 0x20F, "BBB", 255 if seed % 5 == 0 else 1, 0, [1, 2, 255][seed % 3])
        put(0x8FD8C, "B", seed % 4)
        put(0x87298, "II", 0, 0)
        put(0xE0BB9, "B", 0x85)
        put(0xD2104, "II", 0x80130000, 0x80140000)
        put(0xD2350, "I", 0x80150000)
        put(0xD3098, "I", obj)
        put(0xD3840, "I", 3 + seed % 3)
        put(0x130000, "III", *[0x80160000] * 3)
        put(0x140000, "BBB", *[seed % 11] * 3)
        u.mem_write(0x150000, rand.randbytes(256))
        u.mem_write(0x160000, rand.randbytes(128))
        put(
            args,
            "10i",
            1,
            cmd,
            seed % 4,
            [1, -20, 100][seed % 3],
            seed * 250,
            3,
            4,
            5,
            6,
            7,
        )
        w(UC_MIPS_REG_RA, 0x151FFFF0)
        w(UC_MIPS_REG_SP, stack)
        w(UC_MIPS_REG_S0, 0x12345678)
        for i, v in enumerate([1, cmd, args]):
            w(UC_MIPS_REG_A0 + i, v)
        if snapshot:
            snapshot(read, case)
        try:
            u.emu_start(pc, 0x151FFFF0, count=3000)
        except Exception:
            print(case, hex(r(UC_MIPS_REG_PC)), events)
            raise
        assert (
            r(UC_MIPS_REG_PC) == 0x151FFFF0
            and r(UC_MIPS_REG_SP) == stack
            and r(UC_MIPS_REG_S0) == 0x12345678
        )
        if capture:
            capture(read, r(UC_MIPS_REG_V0))
        return (
            r(UC_MIPS_REG_V0),
            events[:],
            hashlib.sha256(
                read(actor, 812)
                + read(obj, 512)
                + read(0x87298, 8)
                + read(0xE0BB8, 8)
                + read(args, 40)
            ).hexdigest(),
        )

    seed = cmd = absent = 0
    return run, visited


cases = (
    [(i, s, False) for i in range(0x90, 0xF5) for s in range(16)]
    + [(0xD3, s, False) for s in range(256)]
    + [(i, 128, False) for i in [0xD4, 0xDD, 0xDF]]
    + [(i, 0, True) for i in range(0x90, 0xF5)]
)

if __name__ == "__main__":
    a, vis = vm(gold)
    b, vis2 = vm(Path(sys.argv[1]).read_bytes())
    bad = {}
    for case in cases:
        x = a(case)
        y = b(case)
        if x != y:
            bad.setdefault(hex(case[0]), (case, x, y))
    print(len(cases), len(vis), len(vis2), len(bad), list(bad))
    for k in list(bad)[:4]:
        print(bad[k])
    assert not bad and vis == vis2 and len(vis) == 39
