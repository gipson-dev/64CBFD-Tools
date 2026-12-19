"""Check the camera entry callback and its helper arguments against a state model."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x1511FC60
CAM = 0x80110000
ACTOR = 0x80120000
LINK = 0x80130000
COMMAND = 0x151C9BA0
MOTION = 0x151216F8
NORMALIZE = 0x15048758
SPECIAL = {9, 56, 57, 55, 59, 21, 38, 58}


def cases():
    for kind in [
        0,
        2,
        3,
        9,
        10,
        12,
        15,
        18,
        19,
        21,
        26,
        28,
        38,
        52,
        55,
        56,
        57,
        58,
        59,
        77,
    ]:
        for bits in range(128):
            yield kind, bits


def put(data, off, value, fmt="f"):
    struct.pack_into(">" + fmt, data, off, value)


def setup(kind, bits):
    cam = bytearray(0xA00)
    for off, value in [
        (574, kind),
        (572, bits & 1),
        (2348, bits >> 1 & 1),
        (1932, bits >> 2 & 1),
    ]:
        cam[off] = value
    for off, value in [
        (52, 64 if bits & 8 else 12),
        (132, 0x7FF),
        (308, 13),
        (976, ACTOR),
        (980, LINK),
        (1520, 2 if bits & 16 else 0),
        (1956, 99),
    ]:
        put(cam, off, value, "I")
    for off, value in [
        (400, 10),
        (408, 23),
        (700, 8),
        (704, -8),
        (708, 7),
        (760, 5),
        (768, 3),
        (836, 35),
        (840, 15),
        (852, 83),
        (880, 160 if bits & 32 else 95),
        (884, 147),
        (892, 30),
        (1912, 12),
        (1916, 36),
        (1936, 19),
        (1940, 11),
        (1944, 99),
    ]:
        put(cam, off, value)
    actor = bytearray(0x200)
    link = bytearray(0x200)
    put(actor, 64, 299)
    put(actor, 122, 0x8000, "H")
    put(link, 18, -8192, "h")
    return cam, actor, link


def model(kind, bits, constants):
    cam, actor, link = setup(kind, bits)
    state = 1856
    calls = []
    yaw = 119
    if bits & 8:
        yaw = 30
    elif kind in SPECIAL:
        yaw = 495
    elif kind == 26 and bits & 64:
        yaw = 299
    if kind == 15:
        yaw = 524
    put(cam, 2122, 60, "h")
    cam[state + 77] = 1
    cam[2124] = int(kind in SPECIAL)
    if kind in SPECIAL:
        calls.append((COMMAND, CAM, kind))
    calls.extend([(MOTION, CAM), (NORMALIZE, CAM + state + 52)])
    if bits & 4:
        yaw += 11
    for off, v in [
        (32, 30),
        (36, 5 if bits & 2 else 147),
        (40, 35 if bits & 2 else 15),
        (44, 13),
        (48, 83),
        (52, yaw),
        (68, 110),
    ]:
        put(cam, state + off, v)
    put(link, 364, yaw)
    if bits & 4 or kind != 28:
        for off in (56, 60):
            put(cam, state + off, 19 if bits & 4 else 27 if kind == 15 else 0)
    put(cam, 840, 60 if kind in SPECIAL | {0, 12} else 30)
    put(cam, 852, -8)
    put(cam, 860, -8)
    put(cam, 1852, 1, "h")
    put(cam, 1956, 0, "I")
    if bits & 1:
        for off, v in [
            (1908, 119),
            (892, 119),
            (924, 119 * constants[0]),
            (404, 23),
            (396, 10),
        ]:
            put(cam, off, v)
    fixed = kind in (10, 2, 18, 3, 52)
    cam[state + 78] = 255 if fixed or bits & 32 else 1
    put(cam, state + 72, 147 if fixed else 110 * constants[1 if bits & 32 else 2])
    put(cam, 132, 0x57F, "I")
    put(cam, 884, 110)
    return cam, actor, link, calls


class CameraEntryTests(unittest.TestCase):
    def test_camera_entry(self):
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
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires retail image and linked build")
        elf = (root / "build/conker.us.elf").read_bytes()
        offset = elf_slot_offset(elf, ENTRY, 1272)
        code = elf[offset : offset + 1272]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x14D110:0x14D608])
        pool = elf_slot_offset(elf, 0x800A3380, 12)
        constants = struct.unpack_from(">3f", elf, pool)
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x220000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(ENTRY, code)
        c.mem_write(0xA3380, elf[pool : pool + 12])

        def hook(cpu, pc, size, n):
            events.append((pc, *(cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(n))))
            for j in range(4):
                cpu.reg_write(UC_MIPS_REG_A0 + j, 0)

        for pc in (MOTION, NORMALIZE, COMMAND):
            c.mem_write(pc, bytes.fromhex("03e0000800000000"))
            c.hook_add(UC_HOOK_CODE, hook, 2 if pc == COMMAND else 1, pc, pc)
        for kind, bits in cases():
            events = []
            data = setup(kind, bits)
            c.mem_write(0xD1940, bytes([66 if bits & 64 else 1]))
            for addr, buf in zip((CAM, ACTOR, LINK), data):
                c.mem_write(addr & 0xFFFFFF, bytes(buf))
            c.reg_write(UC_MIPS_REG_A0, CAM)
            c.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            c.reg_write(UC_MIPS_REG_SP, 0x210000)
            c.emu_start(ENTRY, ENTRY + 2048, count=500)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x210000)
            cam, actor, link, expected = model(kind, bits, constants)
            self.assertEqual(events, expected)
            for addr, buf in zip((CAM, ACTOR, LINK), (cam, actor, link)):
                result = c.mem_read(addr & 0xFFFFFF, len(buf))
                if result != buf:
                    self.fail(
                        (
                            kind,
                            bits,
                            hex(addr),
                            [
                                (j, x, y)
                                for j, (x, y) in enumerate(zip(result, buf))
                                if x != y
                            ][:12],
                        )
                    )
