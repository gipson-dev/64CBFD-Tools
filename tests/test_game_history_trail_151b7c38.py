"""Exercise the linked selector-14 trail through the actor graphics dispatcher."""
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset


class HistoryTrail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conker = Path(__file__).resolve().parents[2] / 'conker'
        cls.elf = (conker / 'build/conker.us.elf').read_bytes()
        cls.rom = (conker / 'conker.us.bin').read_bytes()

    def linked(self, address, size):
        offset = elf_slot_offset(self.elf, address, size)
        return self.elf[offset:offset + size]

    def test_retail(self):
        for address, size in ((0x15147C4C, 208), (0x151B7C38, 1684)):
            offset = address - 0x15000000 + 0x2D4B0
            self.assertEqual(self.linked(address, size), self.rom[offset:offset + size])
        self.assertEqual(self.linked(0x8008A2A4 + 14 * 4, 4), struct.pack('>I', 0x151B7C38))

    def test_wrapped_history(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Requires Unicorn MIPS support')
        actor, records, vertices, dl, eye = 0x12000, 0x13000, 0x14000, 0x15000, 0x16000
        helpers = [0x151462C8, 0x151D5D60, 0x15144B34, 0x15142E24,
                   0x15142B7C, 0x1513F4E4, 0x15142FBC]
        cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        for pc, size in ((0x15147C4C, 208), (0x151B7C38, 1684), (0x8008A2DC, 4),
                         (0x800A4AC8, 32)):
            cpu.mem_write(pc & 0x1FFFFFFF, self.linked(pc, size))

        def simulate_helper(machine, pc, size, data):
            calls.append(pc)
            result = machine.reg_read(reg.UC_MIPS_REG_A0) + 8
            if pc == 0x151D5D60:
                self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_A1), 0xFFFFFFFD)
                self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_A2), 256)
                machine.mem_write(machine.reg_read(reg.UC_MIPS_REG_A3),
                                  struct.pack('>I', vertices if available else 0))
            elif pc == 0x15144B34:
                result = eye
            machine.reg_write(reg.UC_MIPS_REG_V0, result)
            machine.reg_write(reg.UC_MIPS_REG_PC, machine.reg_read(reg.UC_MIPS_REG_RA))

        for pc in helpers:
            cpu.hook_add(uc.UC_HOOK_CODE, simulate_helper, begin=pc, end=pc)
        # Head 1 walks records 0, 2, 1. Place the camera on the segment for zero width.
        for count, available, camera_z in ((1, True, 0), (3, False, 0), (3, True, 0), (3, True, 100)):
            calls = []
            obj = bytearray(160)
            obj[0x31] = 14
            obj[0x25] = 3
            obj[0x2C:0x2F] = bytes([count, 1, 1])
            struct.pack_into('>I', obj, 0x94, records)
            cpu.mem_write(actor, bytes(obj))
            cpu.mem_write(eye, struct.pack('>fff', 0, 0, camera_z))
            for j, x in enumerate((30, 10, 20)):
                cpu.mem_write(records + 20 * j, struct.pack('>ffffB3x', x, 0, 100, 0, x))
            cpu.mem_write(vertices, b'X' * 256)
            cpu.mem_write(dl, b'X' * 80)
            cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
            cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
            cpu.reg_write(reg.UC_MIPS_REG_A0, dl - 8)
            cpu.reg_write(reg.UC_MIPS_REG_A1, actor)
            cpu.reg_write(reg.UC_MIPS_REG_A2, 0x1234FFFD)
            cpu.emu_start(0x15147C4C, 0x15001000, count=2000)
            self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000)
            self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
            drawn = count >= 2 and available
            self.assertEqual(calls, helpers if drawn else helpers[:1 if count < 2 else 2])
            self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_V0), dl + 64 * drawn)
            expected = bytearray(b'X' * 256)
            packets = bytearray(b'X' * 80)
            if drawn:
                width = 0 if camera_z else 29
                for j, x in enumerate((30, 20, 10)):
                    for side, (y, u) in enumerate(((-width, 5), (width, 8100))):
                        struct.pack_into('>6h3sB', expected, j * 32 + side * 16,
                                         x, y, 100, 0, u, 0, b'XXX', x)
                for j in range(2):
                    struct.pack_into('>4I', packets, 32 + j * 16,
                                     0x01004008, vertices + 32 * j, 0x06000204, 0x00020604)
            self.assertEqual(cpu.mem_read(vertices, 256), expected)
            self.assertEqual(cpu.mem_read(dl, 80), packets)
