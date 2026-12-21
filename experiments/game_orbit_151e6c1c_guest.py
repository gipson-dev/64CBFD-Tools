"""Compare the compact IDO menu camera to retail with ROM sine, spline and tables.
Waypoint positions, sound and actor lookup are controlled fixtures.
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
slot = rom[0x2140CC:0x215270]
pc = 0x151E6C1C
state, camera, actor, nodes, objects, stack = range(0x80200000, 0x80800000, 0x100000)
calls = {0x15086D48: 1, 0x15086CBC: 1, 0x151149AC: 1, 0x1000D96C: 3}


def cases():
    rng = random.Random(2162)
    for i in range(512):
        page = i % 2
        idx = rng.randrange(8 if page else 6) if i % 8 >= 2 else 0
        buf = bytearray(72)
        turn, speed, zoom, step = rng.choice(
            [
                (0, 0, 0, 0),
                (0.99, 0.05, 0, 0),
                (0.02, -0.05, 0, 0),
                (0.56, 0.05, 0, 0),
                (0, 0, 0.99, 0.05),
                (0, 0, 0.01, -0.05),
                (0, 0, 0.4, 0.01),
                (0, 0, 1, 0),
                (0, 0, 0.2, -0.05),
                (0, 0, 0, 0),
            ]
        )
        buttons = rng.choice([0, 4, 8, 16, 32, 48, 12])
        reverse = rng.randrange(4) if page else 0
        if i < 8:
            turn, speed, zoom, step, buttons, reverse = (
                0,
                0,
                0,
                0,
                32 if page else 4,
                i // 2 if page else 0,
            )
        struct.pack_into(
            ">8fH",
            buf,
            0,
            turn,
            speed,
            zoom,
            step,
            0 if i < 8 else rng.choice([0, 0.3, 1]),
            4,
            -3,
            5,
            buttons,
        )
        buf[42:46] = bytes([reverse, idx, idx, idx])
        buf[62] = page
        buf[67:69] = bytes([rng.randrange(2) if i >= 8 else 0, rng.randrange(2)])
        yield bytes(buf), rng.randrange(3), rng.randrange(1, 5), rng.choice(
            [0.0, 0.5, 1.0]
        ), rng.choice([0, 1, 2, 5, 12]), rng.randrange(4)


def vm(code):
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_map(0x10000000, 0x20000)
    u.mem_write(pc, code)
    u.mem_write(0x15047C00, rom[0x750B0:0x753B0])
    u.mem_write(0x150497E0, rom[0x76C90:0x76D54])
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    for a, v in [(0x8FDD4, state), (0xDBFF0, camera), (0xD2350, nodes)]:
        put(a, "I", v)
    visited = set()
    events = []
    trig = []

    def hook(u, p, n, data):
        args = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
        k = args[0]
        ret = 0
        events.extend([p, *args[: calls[p]]])
        if p == 0x15086D48:
            ret = k
        elif p == 0x15086CBC:
            for a, x in zip(args[1:], (k * k + 3, 2 * k - 4, 100 - k)):
                put(a, "f", x)
        elif p == 0x151149AC:
            if k % 4 != missing:
                ret = objects + (k % 16) * 256
        u.reg_write(UC_MIPS_REG_V0, ret)
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

    for p in calls:
        u.hook_add(UC_HOOK_CODE, hook, begin=p, end=p)

    def block(u, p, n, data):
        visited.add((p - pc) // 4)

    u.hook_add(UC_HOOK_BLOCK, block, begin=pc, end=pc + len(code) - 1)

    def sine(u, p, n, data):
        trig.append(u.reg_read(UC_MIPS_REG_F0))

    def enter(u, p, n, data):
        events.append(u.reg_read(UC_MIPS_REG_F12))

    u.hook_add(UC_HOOK_CODE, enter, begin=0x15047D60, end=0x15047D60)
    for p in (pc + 335 * 4, pc + 348 * 4):
        u.hook_add(UC_HOOK_CODE, sine, begin=p, end=p)
    initial = u.context_save()
    missing = 0

    def run(t):
        nonlocal missing
        buf, player, dt, scale, depth, missing = t
        events.clear()
        trig.clear()
        u.context_restore(initial)
        u.mem_write(state & 0xFFFFFF, buf)
        u.mem_write(camera & 0xFFFFFF, bytes(0x9A0 * 3))
        u.mem_write(actor & 0xFFFFFF, bytes(0x260))
        u.mem_write(objects & 0xFFFFFF, bytes(4096))
        u.mem_write(nodes & 0xFFFFFF, b"\xff" * 1024)
        for k in range(1, 25):
            put(nodes + 16 * k + 9, "B", 16 if k > 16 else 0)
            if depth:
                put(nodes + 16 * k + 13, "B", 32)
        for k in range(1, depth):
            put(nodes + 16 * (31 + k) + 10, "B", 32 + k)
        cam = camera + player * 0x9A0
        put(cam + 0x3D0, "I", actor)
        put(0xBE9E4, "I", dt)
        put(0x8FDD0, "f", scale)
        put(0xE0A97, "B", 6)
        u.reg_write(UC_MIPS_REG_SP, stack)
        u.reg_write(UC_MIPS_REG_RA, 0x151FFFF0)
        u.reg_write(UC_MIPS_REG_A0, player)
        u.emu_start(pc, 0x151FFFF0, count=10000)
        assert (
            u.reg_read(UC_MIPS_REG_PC) == 0x151FFFF0
            and u.reg_read(UC_MIPS_REG_SP) == stack
            and len(trig) == 2
        )
        return (
            tuple(events),
            tuple(trig),
            read(state, 72),
            read(0xE0A97, 1),
            read(cam, 0x3D0),
            read(actor, 0x260),
            read(objects, 4096),
        )

    return run, visited


def main():

    ref, vis = vm(slot)
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_orbit_151e6c1c_schedule import normalize, guard_rows

    syms = {
        n: r[1]
        for _, n, r, _ in symbol_rows((c / "build/conker.us.elf").read_bytes())
        if n
    }
    code, refs = payload(Path(sys.argv[1]), "func_151E6C1C")
    rows = list(guard_rows(code, refs))
    assert len(rows) == 111
    if "--ledger" in sys.argv:
        assert rows == [
            line
            for line in (c / "retail_word_patches.us.csv").read_text().splitlines()
            if ",func_151E6C1C," in line
        ]

    def bind(code, refs):
        return struct.pack(">1129I", *bound_blob(code, refs, syms, elf_order=True))

    assert bind(*normalize(code, refs)) == slot
    test, _ = vm(bind(code, refs))
    seen = set()
    for i, t in enumerate(cases()):
        a = ref(t)
        assert a == test(t), i
        seen.update(a[0])
    assert set(calls) <= seen
    print(i + 1, "cases", len(vis), "retail block starts")


if __name__ == "__main__":
    main()
