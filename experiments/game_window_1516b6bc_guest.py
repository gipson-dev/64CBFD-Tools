"""Compare the compact and scheduled dialogue renderer against the US ROM.
Run from the repository root with python -m tools.experiments.game_window_1516b6bc_guest OBJECT.
Graphics and line drawing callbacks are simulated. Both trig routines use ROM code.
"""

from pathlib import Path
import struct, sys, random, collections

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
from unicorn.mips_const import *

base = Path(__file__).resolve().parents[2] / "conker"
rom = (base / "conker.us.bin").read_bytes()


def vm(code, trig=None):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    pc = 0x1516B6BC
    u.mem_write(pc, code)
    u.mem_write(0x15047C00, rom[0x750B0:0x753B0])
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)
    stack = 0x80600000
    dl = 0x80300000
    w = 0x80200000
    r = w + 0x100
    stop = 0x151FFFF0

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    events = []

    def hook(u, p, n, data):
        a, b, c, e = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        sp = u.reg_read(UC_MIPS_REG_SP)
        rgb = read(0xD2DA8, 3)
        if p == 0x15094F70:
            events.append(
                (
                    "setup",
                    a,
                    b,
                    c,
                    read(e + 6, 5),
                    read(e + 13, 1),
                    read(sp + 16, 20),
                    rgb,
                )
            )
            put(e + 16, "I", b)
            ret = a + 8
        elif p == 0x15095A48:
            events.append(
                ("draw", a, read(b + 6, 5), read(b + 13, 1), read(b + 16, 4), c, e, rgb)
            )
            ret = a + 16
        else:
            events.append(("text", a, b, c, e, read(sp + 16, 8), rgb))
            ret = a + 24
        u.reg_write(UC_MIPS_REG_V0, ret)
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    for p in [0x15094F70, 0x15095A48, 0x1516C934]:
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)
    if trig is not None:

        def enter(u, p, n, data):
            trig.append(u.reg_read(UC_MIPS_REG_F12))

        def leave(u, p, n, data):
            trig.append(u.reg_read(UC_MIPS_REG_F0))

        for p in (0x15047C00, 0x15047D60):
            u.hook_add(UC_HOOK_CODE, enter, begin=p, end=p)
        for p in (pc + 128 * 4, pc + 148 * 4):
            u.hook_add(UC_HOOK_CODE, leave, begin=p, end=p)
    initial = u.context_save()

    def run(t):
        (
            flags,
            state,
            alpha,
            active,
            angle,
            limit,
            scale,
            width,
            height,
            x,
            y,
            colors,
        ) = t
        events.clear()
        u.context_restore(initial)
        for a, n in [(stack - 512, 600), (dl, 512), (w, 320)]:
            u.mem_write(a & 0xFFFFFF, bytes(n))
        put(w + 14, "B", state)
        put(w + 16, "I", r)
        put(w + 21, "B", active)
        put(w + 26, "4B", *colors)
        put(w + 40, "f", scale)
        put(w + 56, "4f", width, height, x, y)
        put(w + 88, "ff", angle, x + 25)
        put(w + 112, "f", x - 9)
        put(r, "I", flags)
        put(r + 40, "3B", 13, 181, 230)
        put(0xE0BDC, "B", alpha)
        put(0xD2DA8, "3B", 19, 21, 24)
        put(0xBE9C0, "B", 1)
        put(0xBE9CC, "I", dl)
        put(0xBEBA4, "i", limit)
        put(0xA4B90, "II", 0x22340, 0x8000)
        for reg, v in [
            (UC_MIPS_REG_SP, stack),
            (UC_MIPS_REG_RA, stop),
            (UC_MIPS_REG_A0, dl),
            (UC_MIPS_REG_A1, w),
            (UC_MIPS_REG_A2, 0xABC),
        ]:
            u.reg_write(reg, v)
        u.emu_start(pc, stop, count=4000)
        assert (
            u.reg_read(UC_MIPS_REG_PC) == stop and u.reg_read(UC_MIPS_REG_SP) == stack
        )
        return (
            u.reg_read(UC_MIPS_REG_V0),
            tuple(events),
            read(w, 320),
            read(dl, 512),
            read(0xD2DA8, 3),
        )

    return run


def cases():
    rng = random.Random(2160)
    for i in range(3072):
        yield (
            i % 16,
            int(i % 47 != 0),
            rng.choice((0, 1, 127, 128, 254, 255)),
            rng.randrange(3),
            rng.choice(
                (
                    0,
                    1.57079632679,
                    3.14159265359,
                    4.71238898,
                    -0.25,
                    6.25,
                    rng.uniform(-10, 10),
                )
            ),
            rng.choice([*range(-1, 23), 100, 100, 100, 100]),
            rng.choice((0.0, 0.5, 1, 1.25)),
            rng.uniform(1, 240),
            rng.uniform(1, 98),
            rng.uniform(-10, 320),
            rng.uniform(-10, 240),
            rng.randbytes(4),
        )


def main():
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_window_1516b6bc_schedule import normalize, guard_rows

    syms = {
        n: r[1]
        for _, n, r, _ in symbol_rows((base / "build/conker.us.elf").read_bytes())
        if n
    }
    code, refs = payload(Path(sys.argv[1]), "func_1516B6BC")

    def bind(c, r):
        return struct.pack(">1135I", *bound_blob(c, r, syms, elf_order=True))

    rows = list(guard_rows(code, refs))
    assert len(rows) == (357 if code[822*4:823*4] == bytes.fromhex("000258c2") else 461)
    if "--ledger" in sys.argv:
        assert rows == [
            line
            for line in (base / "retail_word_patches.us.csv").read_text().splitlines()
            if ",func_1516B6BC," in line
        ]
    raw = bind(code, refs)
    scheduled = bind(*normalize(code, refs))
    slot = rom[0x198B6C:0x199D28]
    assert scheduled == slot
    assert syms["D_8008B4A8"] + 0x51 * 0x34 + 8 == 0x8008C524
    assert struct.unpack_from(">3I", rom, 0x230FDC) == (0x1516AA70, 0, 0x1516B6BC)
    ref = vm(slot)
    tests = [vm(raw), vm(scheduled)]
    counts = collections.Counter()
    for i, t in enumerate(cases()):
        a = ref(t)
        counts[len(a[1]), a[0] == 0x80300000] += 1
        for test in tests:
            if test(t) != a:
                raise ValueError((i, t))
    print(i + 1, counts)


if __name__ == "__main__":
    main()
