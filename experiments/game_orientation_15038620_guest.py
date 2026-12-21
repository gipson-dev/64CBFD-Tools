"""Compare bound actor orientation code against the US slot. Pass binary path and case count."""

from pathlib import Path
from unicorn import *
from unicorn.mips_const import *
import struct, random, sys

c = Path(__file__).resolve().parents[2] / "conker"

rom = (c / "conker.us.bin").read_bytes()
pc = 0x15038620
slot = rom[0x65AD0:0x66F04]
stack = 0x80600000


def vm(code, trace=None):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_write(0x10000000, rom[:0x30000])
    u.mem_write(0x15000000, rom[0x2D4B0:0x22D4B0])
    u.mem_write(pc, code)
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    visited = set()
    events = []
    pending = []

    def words(addr, n):
        return list(struct.unpack(">%dI" % n, read(addr, 4 * n)))

    def finish(u, p, n, data):
        if pending and pending[0] == p:
            for addr, k in pending[1:]:
                trace.extend(words(addr, k))
            pending.clear()

    if trace is not None:
        for j, (x,) in enumerate(struct.iter_unpack(">I", code)):
            if x >> 26 == 3:
                ret = pc + 4 * j + 8
                u.hook_add(UC_HOOK_CODE, finish, begin=ret, end=ret)

    def hook(u, p, n, data):
        ra = u.reg_read(UC_MIPS_REG_RA)
        if not pc <= ra < pc + len(code):
            return
        visited.add((ra - pc - 8) // 4)
        a, b, e, f = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]

        def extra(k):
            return list(
                struct.unpack(">%dI" % k, read(u.reg_read(UC_MIPS_REG_SP) + 16, k * 4))
            )

        if trace is not None:
            trace.append(p)
            if p == 0x15038468:
                trace.extend([e, f, *extra(2)])
                pending.extend([ra, (a, 1), (b, 1)])
            if p == 0x150A8050:
                trace.extend([b, e, f])
                pending.extend([ra, (a, 16)])
            if p == 0x150A7A48:
                trace.extend(words(a, 16) + words(b, 16))
                pending.extend([ra, (e, 16)])
            if p == 0x15049CB8:
                trace.extend(words(a, 16))
                pending.extend([ra, (b, 4)])
            if p == 0x15049C40:
                trace.extend(words(a, 4) + words(b, 4))
                pending.extend([ra, (a, 4), (b, 4)])
            if p == 0x15049EDC:
                trace.extend(words(a, 4) + words(b, 4) + [e])
                pending.extend([ra, (f, 4)])
            if p == 0x1504A140:
                trace.extend(words(a, 4))
                pending.extend([ra, (b, 16)])
            if p == 0x10023A10:
                trace.extend(words(a, 16))
            if p == 0x15021DB8:
                trace.extend(words(f, 3) + extra(2))
            if p == 0x15039ED0:
                trace.extend(
                    [
                        a,
                        *words(b, 1),
                        *words(e, 1),
                        int(bool(f)),
                        int(bool(extra(1)[0])),
                        *extra(5)[1:],
                    ]
                )
        v = 0
        if p == 0x15021DB8:
            events.append((p, read(f, 12), *extra(2)))
            v = int(idx % 7 == 2)
            if v:
                put(a, "f", 232.5)
                put(b, "f", -21.25)
                put(e, "f", 22.0)
        elif p == 0x15039ED0:
            x, *tail = extra(5)
            events.append((p, a, read(b, 4), read(e, 4), bool(f), bool(x), *tail))
            for z, o in [(b, f), (e, x)]:
                val = struct.unpack(">f", read(z, 4))[0]
                if o:
                    put(o, "f", val)
                put(z, "f", max(-125, min(125, val)))
        elif p == 0x10023A10:
            events.append((p, read(a, e)))
            u.mem_write(b & 0xFFFFFF, read(a, e))
        else:
            if p == 0x15038468:
                events.append((p, e, f, *extra(2)))
            elif p == 0x150A8050:
                events.append((p, b, e, f))
            elif p == 0x150A7A48:
                events.append((p, read(a, 64), read(b, 64)))
            elif p == 0x15049CB8:
                events.append((p, read(a, 64)))
            elif p == 0x15049C40:
                events.append((p, read(a, 16), read(b, 16)))
            elif p == 0x15049EDC:
                events.append((p, read(a, 16), read(b, 16), e))
            elif p == 0x1504A140:
                events.append((p, read(a, 16)))
            return
        if trace is not None:
            if p == 0x15021DB8:
                trace.extend([v, *words(a, 1), *words(b, 1), *words(e, 1)])
            if p == 0x15039ED0:
                trace.extend(words(b, 1) + words(e, 1))
        u.reg_write(UC_MIPS_REG_V0, v)
        u.reg_write(UC_MIPS_REG_PC, ra)

    for p in {
        0x10000000 | ((x & 0x3FFFFFF) << 2)
        for x, in struct.iter_unpack(">I", slot)
        if x >> 26 == 3
    }:
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
    idx = 0

    def run(i):
        nonlocal idx
        idx = i
        r = random.Random(2166 + i)
        events.clear()
        actor = 0x800CC2D0 + (i % 2) * 0x32C
        mat = 0x80200000
        st = 0x80201000
        obj = 0x80202000
        focus = 0x800C3FE8
        u.mem_write(0xC3FD0, bytes(48))
        u.mem_write(actor & 0xFFFFFF, bytes(0x32C))
        put(actor + 0x324, "I", st if i % 47 else 0)
        put(actor + 0x1D4, "I", mat)
        put(actor + 0x2FB, "B", 4 if i % 5 == 1 else 0)
        put(actor + 0x318, "I", obj if i % 3 else 0)
        put(obj + 44, "I", 256)
        put(0xC3E78, "B", i % 2)
        put(0xC3FFA, "B", i % 3)
        put(0xBEAC0, "B", int(i % 19 == 3))
        put(0xBEA0C, "B", int(i % 23 == 2))
        put(0xBE9B4, "B", int(i % 29 == 4))
        put(0xBE9E4, "I", r.randint(1, 4))
        put(0xC35EA, "B", int(i % 11 == 1))
        put(
            focus,
            "3f",
            *([-99999] * 3 if i % 6 == 0 else [r.uniform(-50, 50) for _ in range(3)])
        )
        put(
            st,
            "12f",
            *([-99999] * 6 if i % 8 == 3 else [r.uniform(-175, 175) for _ in range(6)]),
            *[r.uniform(-8, 8) for _ in range(6)]
        )
        put(
            st + 48,
            "10B6h",
            *[r.choice([0, 1, 2, 7, 10, 40]) for _ in range(3)],
            *[r.choice([0, 0, 1, 8, 10]) for _ in range(3)],
            *[r.choice([0, 4]) for _ in range(3)],
            0,
            *[r.randint(-31, 31) for _ in range(6)]
        )
        for j in range(2):
            put(
                mat + j * 64,
                "16f",
                *[r.uniform(-0.25, 0.25) + int(k % 5 == 0) for k in range(16)]
            )
        args = [
            0,
            int(i % 17 != 0),
            focus,
            i % 2,
            0,
            i % 3,
            i % 3,
            r.randrange(4),
            r.randrange(2),
            int(i % 4 == 1),
            r.randrange(15),
            i % 2,
            r.randrange(4),
        ]

        def state_words():
            return (
                words(mat, 32)
                + words(st, 12)
                + list(read(st + 48, 10))
                + list(struct.unpack(">6H", read(st + 58, 12)))
                + [read(actor + 0x2CA, 1)[0]]
                + words(0xC3FD0, 3)
                + [read(0xC3FDC, 1)[0]]
                + words(0xC3FE0, 2)
                + words(focus, 3)
            )

        if trace is not None:
            trace.extend(
                args
                + [
                    read(q, 1)[0]
                    for q in (
                        0xC3FFA,
                        0xBEAC0,
                        0xBEA0C,
                        0xBE9B4,
                        0xC35EA,
                        actor + 0x2FB,
                    )
                ]
                + words(0xBE9E4, 1)
                + [
                    int(bool(words(actor + 0x324, 1)[0])),
                    int(bool(words(actor + 0x318, 1)[0])),
                ]
                + words(0x981A0 + args[5] * 16, 4)
                + words(0x9864C, 5)
                + state_words()
            )
        for k in range(4):
            u.reg_write(UC_MIPS_REG_A0 + k, args[k])
        put(stack + 16, "9I", *args[4:])
        u.reg_write(UC_MIPS_REG_RA, 0x151FFFF0)
        u.reg_write(UC_MIPS_REG_SP, stack)
        try:
            u.emu_start(pc, 0x151FFFF0, count=40000)
        except Exception:
            print(i, hex(u.reg_read(UC_MIPS_REG_PC)), [hex(x[0]) for x in events])
            raise
        assert u.reg_read(UC_MIPS_REG_PC) == 0x151FFFF0
        if trace is not None:
            assert not pending
            trace.extend(state_words())
        return events.copy(), read(mat, 128) + read(st, 70) + read(
            actor + 0x2CA, 1
        ) + read(0xC3FD0, 36)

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
                [(j, k, h) for j, (k, h) in enumerate(zip(x, z)) if k != h][:1],
                [(j, k, h) for j, (k, h) in enumerate(zip(y, t)) if k != h][:15],
            )
            sys.exit(1)
    assert len(v) == len(w) == 27
    print(i + 1, len(v), len(w))
