"""Replay the jump handler against retail, including nonzero prior stack data.
Invoke from the checkout with python -m tools.experiments.game_jump_1505f298_guest OBJECT [--ledger].
The twelve external helpers record their arguments and memory at entry.
Some mutate state to check reloads. They are not a full game simulation.
"""

from pathlib import Path
import struct, sys, random, collections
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
slot = rom[0x8C748:0x8D90C]
pc = 0x1505F298
calls = {
    0x15052408: 1,
    0x1506045C: 5,
    0x1505E650: 7,
    0x1506160C: 5,
    0x1506E46C: 3,
    0x15060A30: 2,
    0x15052F58: 2,
    0x151AE264: 1,
    0x100109D0: 1,
    0x1000FA64: 12,
    0x151C6EA0: 3,
    0x1506AF74: 0,
}
actor = 0x80200000
state = 0x80201000
pad = 0x80202000
stack = 0x80600000
stop = 0x151FFFF0


def vm(code):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_map(0x10000000, 0x20000)
    u.mem_write(pc, code)
    u.mem_write(0x99634, rom[0x23E0F4:0x23E14C])
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def write(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    events = []
    visited = set()

    def hook(u, p, n, data):
        sp = u.reg_read(UC_MIPS_REG_SP)
        args = [
            (
                u.reg_read(UC_MIPS_REG_A0 + i)
                if i < 4
                else struct.unpack(">I", read(sp + 4 * i, 4))[0]
            )
            for i in range(calls[p])
        ]
        ret = 0
        if p == 0x1506E46C:
            addr = args[1]
            args[1] = struct.unpack(">I", read(addr, 4))[0]
            write(addr, "I", 0x781)
            ret = mode & 1
        events.append((p, tuple(args), read(actor, 0x32C), read(state, 0x1AC)))
        if p == 0x1506045C and mode & 2:
            write(state + 0x95, "B", 1)
        if p == 0x15052408 and mode & 4:
            write(actor + 0xAD, "B", 0)
        if p == 0x1506160C and mode & 8:
            write(state + 0x17, "B", 1)
        u.reg_write(UC_MIPS_REG_V0, ret)
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    for p in calls:
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)

    def block(u, p, n, data):
        if pc <= p < pc + len(code):
            visited.add((p - pc) // 4)

    u.hook_add(UC_HOOK_BLOCK, block, begin=pc, end=pc + len(code) - 1)
    initial = u.context_save()
    mode = 0

    def run(t):
        nonlocal mode
        a, s, buttons, stick, pressed, level, multi, dt, version, linked, seed, mode = t
        events.clear()
        u.context_restore(initial)
        u.mem_write(actor & 0xFFFFFF, a)
        u.mem_write(state & 0xFFFFFF, s)
        write(pad, "Hbb", buttons, 0, stick)
        write(0xCC288, "I", pressed)
        write(0xBE9F0, "I", level)
        write(0xBE616, "B", multi)
        write(0xBE9A0, "B", dt)
        write(0xCC27C, "B", version)
        write(0xCBFA8 + 0x32C, "B", linked)
        u.mem_write((stack & 0xFFFFFF) - 256, bytes(300))
        write(stack - 4, "I", seed)
        for reg, v in [
            (UC_MIPS_REG_SP, stack),
            (UC_MIPS_REG_RA, stop),
            (UC_MIPS_REG_A0, actor),
            (UC_MIPS_REG_A1, pad),
        ]:
            u.reg_write(reg, v)
        u.emu_start(pc, stop, count=5000)
        assert (
            u.reg_read(UC_MIPS_REG_PC) == stop and u.reg_read(UC_MIPS_REG_SP) == stack
        )
        return tuple(events), read(actor, 0x32C), read(state, 0x1AC)

    return run, visited


def cases(n=6000):
    r = random.Random(2161)
    pick = r.choice
    for i in range(n):
        a = bytearray(0x32C)
        s = bytearray(0x1AC)

        def f(k, v):
            struct.pack_into(">f", a, k, v)

        def h(k, v):
            struct.pack_into(">H", a, k, v)

        def sh(k, v):
            struct.pack_into(">H", s, k, v)

        struct.pack_into(">I", a, 0x31C, state)
        a[4] = pick([1] * 12 + [150])
        a[0x1CA] = 1
        f(0x14, -30.25)
        f(0x18, pick([0, 50, 130, 135, 139, 140, 145, 170, 195, 200, 241]))
        f(0x1C, pick([-23.1, 13.8]))
        f(0x20, pick([-18, -8, 0, 4, 12]))
        f(0x24, 3)
        f(0x28, pick([0, 0, 0, -17, 1, 2, 55, 60, 180]))
        f(0x3C, pick([0, 2, 4, 8, 9, 10, 20]))
        f(0x44, pick([0, 3.9, 4, 8]))
        f(0x4C, 1.5)
        f(0xC0, 5)
        f(0x118, pick([200, 200, 200, -10000, 100]))
        f(0x180, 0)
        a[0x81] = pick([0, 1, 2, 0x82])
        a[0x100] = 255
        a[0x89] = pick([0, 0, 4, 0, 255])
        h(0x84, pick([0] * 9 + [0x3B, 0x3C, 0xE9, 0x262]))
        h(0x186, pick([0, 12, 19]))
        a[0x110] = pick([0, 0, 1])
        a[0x13C] = pick([0] * 8 + [1, 100, 101])
        s[0x31] = pick([0] * 8 + [1, 2, 3, 12, 16, 18, 19, 60, 61])
        s[0x4E] = pick([0] * 7 + [1, 2])
        s[0x4F] = pick([0] * 6 + [2])
        sh(0x4C, 0x8152)
        sh(0x68, pick([0, 0x2134, 0xF234]))
        s[0x7B] = pick([0, 0, 0, 7, 8])
        s[0x78] = pick([0, 0x21, 0x27])
        s[0x11A] = pick([0] * 8 + [1, 2, 3])
        a[0xAD] = pick([0] * 9 + [1, 1, 1, 100])
        a[0x137] = pick([0] * 9 + [1, 1])
        a[0x65] = pick([0] * 9 + [1, 1])
        for k in (0x17, 0x1A, 0x53, 0x55, 0x84, 0x95, 0x98):
            s[k] = int(r.randrange(10) == 0)
        s[0x21] = pick([0, 1])
        s[0x22] = pick([0, 1, 106, 255])
        sh(8, pick([0] * 9 + [1, 0xFFFF]))
        if i % 101 == 0:
            a[0x104] = 1
        if i % 103 == 1:
            a[0x1CA] = 0
        if i % 103 == 2:
            sh(0x46, 1)
        if i % 103 == 3:
            s[0x36] = 100
        if i % 103 == 4:
            s[0x6B] = 1
        if i % 103 == 5:
            a[0x8A] = 1
        yield (
            bytes(a),
            bytes(s),
            pick([0, 0x10, 0x2000, 0x4000, 0x8000, 0xC000, 0xA000]),
            pick([-80, -51, -50, 0, 50, 51, 80]),
            pick([0, 0x8000, 0x4000, 0xC000, 0x8000]),
            pick([0x23, 0x29, 0]),
            pick([0, 0, 0, 1]),
            pick([1, 2, 3]),
            pick([0, 1]),
            pick([0x23, 0x28, 0x8A, 0x76]),
            pick([0, 0, 0x321]),
            r.randrange(16),
        )


def main():
    ref, vis = vm(slot)
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_jump_1505f298_schedule import normalize, guard_rows

    syms = {
        n: r[1]
        for _, n, r, _ in symbol_rows((c / "build/conker.us.elf").read_bytes())
        if n
    }
    code, refs = payload(Path(sys.argv[1]), "func_1505F298")
    rows = list(guard_rows(code, refs))
    assert len(rows) == 201
    if "--ledger" in sys.argv:
        assert rows == [
            line
            for line in (c / "retail_word_patches.us.csv").read_text().splitlines()
            if ",func_1505F298," in line
        ]

    def bind(code, refs):
        return struct.pack(">1137I", *bound_blob(code, refs, syms, elf_order=True))

    assert bind(*normalize(code, refs)) == slot
    test, _ = vm(bind(code, refs))
    cnt = collections.Counter()
    seeded = 0
    for i, t in enumerate(cases()):
        a = ref(t)
        b = test(t)
        if t[-2] and t[0][0xAD] == 100 and a != ref(t[:-2] + (0, t[-1])):
            seeded += 1
        cnt.update(p for p, *_ in a[0])
        if a != b:
            print("case", i, t[2:])
            for z in (a, b):
                print([(hex(p), args) for p, args, *_ in z[0]])
            for x, y in zip(a[1:], b[1:]):
                print(
                    [(hex(j), m, n) for j, (m, n) in enumerate(zip(x, y)) if m != n][
                        :10
                    ]
                )
            raise SystemExit(1)
    assert set(cnt) == set(calls) and seeded > 0
    print(
        i + 1,
        "cases",
        len(vis),
        "blocks",
        seeded,
        "stack-sensitive",
        [(hex(p), v) for p, v in cnt.items()],
    )


if __name__ == "__main__":
    main()
