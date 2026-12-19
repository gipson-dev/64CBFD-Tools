"""Exercise the actor transition with deterministic effect and random helpers."""

import itertools
import random
import struct
import unittest
from pathlib import Path

ENTRY = 0x1511C638
ACTOR = 0x80110000
RNG = 0x150ADA20
POSITIONAL = 0x1000FA64
SOUND = 0x10010F30
CHANNEL = 0x15173C60
CHILD = 0x15170F4C
TRIGGER = 0x150B2740
CALLBACK = 0x1000EC24


def cases():
    rng = random.Random(803)
    for (
        state,
        category,
        refresh,
        delay,
        level,
        step,
        channel,
        mode,
    ) in itertools.product(
        range(4),
        (4, 6),
        (0, 1),
        (-1, 0),
        (0, 225, 226),
        (1, 2),
        (255, 19),
        (0, 1, 2, 3, 4),
    ):
        yield (
            state,
            category,
            refresh,
            delay,
            level,
            step,
            channel,
            mode,
            [rng.getrandbits(32) for _ in range(6)],
        )


def model(state, category, refresh, delay, level, step, channel, mode, draws):
    flags = [85, 86, 87]
    calls = []

    def enable(on):
        flags[0] = 255 * on
        flags[1] = int(on)
        if category == 4:
            flags[2] = int(on)

    def send(value):
        if channel != 255:
            calls.append((CHANNEL, value, channel))

    def sound(n, pan):
        calls.append((SOUND, n, 32767, pan, 0, 0))

    if state == 1:
        state = 0
        enable(False)
        send(0)
    if refresh:
        enable(state == 3)
    if state == 2:
        if delay < 0:
            delay += step
        else:
            if level == 0:
                if mode == 1:
                    calls.append((CHILD, ACTOR + 160, 255, 0))
                    sound(702, 64)
                elif mode == 3:
                    calls.append((TRIGGER, 0x9B, 255))
                elif mode == 0:
                    for pair in range(3):
                        calls.extend([(RNG,), (RNG,)])
                        count = 5 if pair else 3
                        first = draws[2 * pair] % count
                        second = (first + 1 + draws[2 * pair + 1] % (count - 1)) % count
                        if pair == 0:
                            ids = (694, 701, 702)
                            sound(695, 64)
                            sound(ids[first], 10)
                            sound(ids[second], 54)
                        else:
                            for n, angle in zip(
                                (first, second), (512, 0) if pair == 1 else (768, 256)
                            ):
                                calls.append(
                                    (
                                        POSITIONAL,
                                        689 + n,
                                        0xFFFFFFF9,
                                        45,
                                        0xFFFF8000,
                                        16384,
                                        10001,
                                        10000,
                                        CALLBACK,
                                        65566 if pair == 1 else 60,
                                        0,
                                        angle,
                                        0,
                                    )
                                )
            enable(True)
            level = min(255, level + 30 * step)
            send(level)
            if level == 255:
                state, delay, level = 3, 0, 0
    return [state + 0xA4, delay, level, *flags], calls


class TransitionTests(unittest.TestCase):
    def test_transition(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS,
                UC_HOOK_CODE,
                UC_MODE_BIG_ENDIAN,
                UC_MODE_MIPS32,
                Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0,
                UC_MIPS_REG_PC,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()
        off = elf_slot_offset(elf, ENTRY, 1268)
        code = elf[off : off + 1268]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x149AE8:0x149FDC])
        pool = elf_slot_offset(elf, 0x800A2F84, 6)
        self.assertEqual(struct.unpack_from(">3H", elf, pool), (694, 701, 702))
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        for base, size in [
            (0, 0x220000),
            (0x15000000, 0x200000),
            (0x10000000, 0x20000),
        ]:
            c.mem_map(base, size)
        c.mem_write(ENTRY, code)
        c.mem_write(0xA2F84, elf[pool : pool + 6])

        def hook(cpu, pc, size, n):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(min(n, 4))]
            if n > 4:
                args.extend(
                    struct.unpack(
                        ">" + "I" * (n - 4),
                        cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 4 * (n - 4)),
                    )
                )
            actual.append((pc, *args))
            cpu.reg_write(UC_MIPS_REG_V0, next(values) if pc == RNG else 0xDEAD)

        for pc, n in [
            (RNG, 0),
            (POSITIONAL, 12),
            (SOUND, 5),
            (CHANNEL, 2),
            (CHILD, 3),
            (TRIGGER, 2),
        ]:
            c.mem_write(pc, bytes.fromhex("03e0000800000000"))
            c.hook_add(UC_HOOK_CODE, hook, n, pc, pc)
        for case in cases():
            state, category, refresh, delay, level, step, channel, mode, draws = case
            values = iter(draws)
            actual = []
            data = bytearray([0x33] * 480)
            data[115] = 0xA4 + state
            data[138], data[270], data[430] = 85, 86, 87
            struct.pack_into(">hhh", data, 16, -7, 45, -32768)
            struct.pack_into(">ii", data, 124, delay, level)
            struct.pack_into(">i", data, 60, channel)
            struct.pack_into(">I", data, 220, 0xFFFF9B00 + mode)
            c.mem_write(0x110000, bytes(data))
            c.mem_write(0xBE9E4, struct.pack(">i", step))
            c.mem_write(0xBE9F0, struct.pack(">i", category))
            c.mem_write(0xBE9B4, bytes([refresh]))
            c.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            c.reg_write(UC_MIPS_REG_SP, 0x210000)
            c.reg_write(UC_MIPS_REG_A0, ACTOR)
            c.emu_start(ENTRY, ENTRY + 2048, count=600)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x210000)
            result, expected = model(*case)
            self.assertEqual(actual, expected, case)
            data[115], delay, level, data[138], data[270], data[430] = result
            struct.pack_into(">ii", data, 124, delay, level)
            self.assertEqual(c.mem_read(0x110000, 480), data, case)
