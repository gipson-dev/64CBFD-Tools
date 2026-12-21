"""Exercise the chain updater with controlled allocation and random callbacks."""

from pathlib import Path
import struct, sys, math, random
from unicorn import (
    Uc,
    UC_ARCH_MIPS,
    UC_MODE_BIG_ENDIAN,
    UC_MODE_MIPS32,
    UC_HOOK_CODE,
    UC_HOOK_BLOCK,
)
from unicorn.mips_const import *

c = Path(__file__).resolve().parents[2] / "conker"
rom = (c / "conker.us.bin").read_bytes()
pc = 0x1503B9BC
slot = rom[0x68E6C:0x6A048]
motion, state, mat, cam, stack = range(0x80200000, 0x80700000, 0x100000)
actor = 0x800CC2D0


def cases():
    r = random.Random(2163)
    for i in range(2048):
        idx = r.randrange(4 if i < 768 else 8)
        obj = bytearray(812)
        record = bytearray(80)
        camera = bytearray(0x9A0)

        def pack(buf, off, fmt, *v):
            struct.pack_into(">" + fmt, buf, off, *v)

        pack(obj, 4, "B", r.choice([0, 1, 2, 3, 4, 128, 176]))
        pack(obj, 20, "3f", -3, 10, 23)
        pack(obj, 40, "f", r.choice([0, 0, 0.6, 5]))
        pack(obj, 60, "2f", r.choice([0, 0, 0, -1, 4, 32, 80]), r.uniform(-120, 180))
        pack(obj, 118, "H", r.randrange(65536))
        pack(
            obj,
            132,
            "H",
            r.choice([34, 36, 209, 27, 395, 290, 296, 297, 298, 10, 98, 12, 5]),
        )
        pack(obj, 184, "f", r.choice([0, 1]))
        pack(obj, 332, "ff", 1.125, 0.875)
        pack(obj, 468, "I", mat if i % 17 else 0)
        pack(obj, 763, "B", r.choice([0, 0, 0, 1, 2]))
        pack(obj, 765, "B", i % 37 == 0)
        pack(obj, 792, "II", cam if i % 3 else 0, motion if i % 29 else 0)
        pack(camera, 44, "I", 256 if i % 5 else 0)
        pack(camera, 904, "f", -18 if i % 7 == 0 else 0)
        for k in [760, 768, 1868, 1876]:
            pack(camera, k, "f", r.uniform(-25, 25))
        pack(record, 0, "15f", *[r.uniform(-15, 15) for j in range(15)])
        pack(
            record,
            60,
            "ffffhB",
            r.choice([0, 357]),
            r.choice([0, 9, 355, -355]),
            r.choice([10, -11, 25, -30]),
            76,
            r.choice([0, 0, 1, 10]),
            r.choice([0, 1, 3, 29, 30]),
        )
        yield idx, bytes(obj), bytes(record), bytes(camera), r.randrange(
            1, 5
        ), i % 11 == 0, i % 13 == 0, i % 41 == 0, i % 19 == 0, i % 23 == 0, r.choice(
            [0, 59]
        ), i % 2, r.randrange(
            130
        ), i + 5


def vm(code, render=False, trace=False):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(pc, code)
    u.mem_write(0x1503B7C0, rom[0x68C70:0x68CF0])
    u.mem_write(0x1503CB98, rom[0x6A048:0x6A3CC])
    u.mem_map(0x10000000, 0x30000)
    u.mem_write(0x10026530, rom[0x26530:0x26540])
    u.mem_write(0x15048360, rom[0x75810:0x76000])
    u.mem_write(0x15047C00, rom[0x750B0:0x753B0])
    u.mem_write(0x1503B95C, rom[0x68E0C:0x68E6C])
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

    for k in range(28):
        put(mat + 64 * k + 48, "fff", k + 4, k / 2 - 3, 10 - k)
    visited = set()
    events = []
    trig = []
    writes = []

    def observe(u, p, n, data):
        rs, rt, size, off = data
        addr = (u.reg_read(UC_MIPS_REG_0 + rs) + off) & 0xFFFFFFFF
        value = u.reg_read(rt)
        if not (stack - 4096 <= (addr | 0x80000000) < stack + 128):
            writes.append(
                (len(events), addr & 0xFFFFFF, size, value & ((1 << (size * 8)) - 1))
            )

    if trace:
        for i, (w,) in enumerate(struct.iter_unpack(">I", code)):
            op = w >> 26
            if op in (40, 41, 43, 57):
                rs = w >> 21 & 31
                if rs == 29:
                    continue
                rt = (UC_MIPS_REG_F0 if op == 57 else UC_MIPS_REG_0) + (w >> 16 & 31)
                p = pc + i * 4
                u.hook_add(
                    UC_HOOK_CODE,
                    observe,
                    (
                        rs,
                        rt,
                        {40: 1, 41: 2, 43: 4, 57: 4}[op],
                        (w & 65535) - 65536 * bool(w & 32768),
                    ),
                    begin=p,
                    end=p,
                )
    seed = 0

    def rand():
        nonlocal seed
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        return seed

    def hook(u, p, n, data):
        args = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        f, g = [u.reg_read(UC_MIPS_REG_F12 + i) for i in (0, 2)]
        if p == 0x1503B7C0:
            events.extend([p, args[0]])
            return
        elif p == 0x10003C40:
            assert args == [80, 1, 0, 0]
            u.reg_write(UC_MIPS_REG_V0, state)
        elif p == 0x100226F0:
            assert args[:2] == [state, 80]
            u.mem_write(state & 0xFFFFFF, bytes(80))
        elif p == 0x150ADA20:
            v = rand()
            if pc <= u.reg_read(UC_MIPS_REG_RA) < pc + len(code):
                events.extend([p, v])
            u.reg_write(UC_MIPS_REG_V0, v)
        elif p == 0x1503CB98:
            # Only the mode-2 renderer consumes the blend argument.
            if args[1] != 2:
                args[2] = 0
            events.extend([p, *args])
            if render:
                return
        elif p in (0x150A9B0C, 0x150440A0, 0x15043EC8):
            # Capture matrix construction commands. Supply an identity basis to the next segment.
            words = 10 if p == 0x150440A0 else 7
            extra = struct.unpack(
                ">%dI" % (words - 4),
                read(u.reg_read(UC_MIPS_REG_SP) + 16, (words - 4) * 4),
            )
            events.extend([p, 0 if p == 0x150A9B0C else args[0], *args[1:], *extra])
            put(args[0] + 16, "fff", 0, 1, 0)
        elif p in (0x15047C00, 0x15047D60):
            events.extend([p, f])
            return
        else:
            if pc <= u.reg_read(UC_MIPS_REG_RA) < pc + len(code):
                events.extend([p, f])
                if p != 0x15048360:
                    events.append(g)
            return
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    for p in [
        0x10003C40,
        0x100226F0,
        0x150A9B0C,
        0x150440A0,
        0x15043EC8,
        0x1503B7C0,
        0x150ADA20,
        0x1503CB98,
        0x15048360,
        0x150484A0,
        0x15048A70,
        0x15047C00,
        0x15047D60,
    ]:
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)

    def angleout(u, p, n, data):
        events.append(u.reg_read(UC_MIPS_REG_F0) & 0xFFFFFFFF)

    for i, (word,) in enumerate(struct.iter_unpack(">I", code)):
        if word >> 26 == 3 and (word & 0x3FFFFFF) * 4 in [
            0x5048360,
            0x50484A0,
            0x5048A70,
        ]:
            resume = pc + (i + 2) * 4
            u.hook_add(UC_HOOK_CODE, angleout, begin=resume, end=resume)

    def trigout(u, p, n, data):
        trig.append(u.reg_read(UC_MIPS_REG_F0) & 0xFFFFFFFF)

    for p in (pc + 4 * i for i in (308, 342, 499, 502, 728, 739)):
        if code == slot:
            u.hook_add(UC_HOOK_CODE, trigout, begin=p, end=p)

    def block(u, p, n, data):
        visited.add((p - pc) // 4)

    u.hook_add(UC_HOOK_BLOCK, block, begin=pc, end=pc + len(code) - 1)
    initial = u.context_save()

    def run(t, fill=0):
        nonlocal seed
        (
            idx,
            obj,
            rec,
            camera,
            dt,
            pause,
            freeze,
            reset,
            missing,
            dirty,
            action,
            level,
            scale,
            seed,
        ) = t
        events.clear()
        trig.clear()
        writes.clear()
        u.context_restore(initial)
        u.mem_write((stack & 0xFFFFFF) - 512, bytes([fill]) * 600)
        u.mem_write((actor & 0xFFFFFF) + idx * 812, obj)
        u.mem_write(state & 0xFFFFFF, rec)
        u.mem_write(cam & 0xFFFFFF, camera)
        put(motion + 284, "I", 0 if missing else state)
        put(motion + 120, "B", action)
        put(0xC4000, "B", 128 | (dirty << idx))
        put(0xC4008, "fff", 0, 0, 0)
        put(0xBE9E4, "I", dt)
        put(0xDBFF4, "I", reset)
        for a, v in [
            (0xBEAC0, pause),
            (0xBEA0C, freeze),
            (0xC35EA, level),
            (0xC3C9D, scale),
        ]:
            put(a, "B", v)
        for j in range(8):
            u.reg_write(UC_MIPS_REG_S0 + j, 0x77880000 + j)
        u.reg_write(UC_MIPS_REG_SP, stack)
        u.reg_write(UC_MIPS_REG_RA, 0x151FFFF0)
        u.reg_write(UC_MIPS_REG_A0, idx)
        u.emu_start(pc, 0x151FFFF0, count=12000)
        assert (
            u.reg_read(UC_MIPS_REG_PC) == 0x151FFFF0
            and u.reg_read(UC_MIPS_REG_SP) == stack
        )
        assert all(u.reg_read(UC_MIPS_REG_S0 + j) == 0x77880000 + j for j in range(8))
        return tuple(events), read(state, 80), read(0xC4000, 1), read(0xC4008, 12)

    run.trig = trig
    run.writes = writes
    return run, visited


def main():
    base, vis = vm(slot, True)
    check, _ = vm(Path(sys.argv[1]).read_bytes(), True)
    ref, _ = vm(slot, True, True)
    test, _ = vm(Path(sys.argv[1]).read_bytes(), True, True)
    modes = set()
    draws = 0
    count = 0
    reordered = 0
    for i, t in enumerate(cases()):
        a = ref(t, 0x35)
        b = test(t, 0x45)
        assert a == base(t, 0x35) and b == check(t, 0x45)
        if a != b:
            print("mismatch", i, a[0][:32], b[0][:32])
            raise AssertionError("outputs")

        def grouped(records):
            bank = {}
            for epoch, addr, size, value in records:
                for n in range(size):
                    bank.setdefault((epoch, addr + n), []).append(
                        (value >> ((size - 1 - n) * 8)) & 255
                    )
            return bank

        if grouped(ref.writes) != grouped(test.writes):
            print(i, ref.writes[:12], test.writes[:12])
            raise AssertionError("different external byte writes")
        count += len(ref.writes)
        reordered += ref.writes != test.writes
        if 0x1503CB98 in a[0]:
            modes.add(a[0][a[0].index(0x1503CB98) + 2])
            assert a[0].count(0x150440A0) == 4 and a[0].count(0x15043EC8) == 4
            draws += 1
        if a != b:
            print(i, t[4:])
            for x, y in zip(a, b):
                print(
                    [
                        (j, hex(k), hex(l))
                        for j, (k, l) in enumerate(zip(x, y))
                        if k != l
                    ][:6],
                    len(x),
                    len(y),
                )
            raise SystemExit(1)
    assert modes == {1, 2}
    print(
        i + 1,
        "cases",
        len(vis),
        "block starts",
        draws,
        "rendered",
        modes,
        count,
        "external stores",
        reordered,
        "cases with reordered stores",
    )


if __name__ == "__main__":
    main()
