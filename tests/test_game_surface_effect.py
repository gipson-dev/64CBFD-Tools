"""Check command 42's surface effect and its mode 43 update."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.pad_generated_object import parse_object


class SurfaceEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / 'conker'
        cls.elf = (root / 'build/conker.us.elf').read_bytes()
        cls.binary = (root / 'conker.us.bin').read_bytes()
        _, cls.symbols, cls.refs = parse_object(root / 'build/src/game/generated_129EE0.c.o')
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            cls.guards = [row['function'] for row in csv.DictReader(stream)
                          if row['filename'] == 'generated_129EE0']

    def linked(self, address, size):
        start = elf_slot_offset(self.elf, address, size)
        return self.elf[start:start + size]

    def test_retail_slots_and_callback(self):
        for address, length, bindings in [(0x150FCF1C, 148, 5), (0x150FCFD4, 1344, 27),
                                         (0x150FD514, 1528, 53)]:
            with self.subTest(address=hex(address)):
                offset = address - 0x15000000 + 0x2D4B0
                self.assertEqual(self.linked(address, length), self.binary[offset:offset + length])
                name = f'func_{address:08X}'
                start = self.symbols[name]['value']
                self.assertEqual(self.symbols[name]['size'], length)
                self.assertEqual(sum(len(v) for k, v in self.refs.items()
                                     if start <= k < start + length), bindings)
        self.assertNotIn('func_150FCF1C', self.guards)
        self.assertNotIn('func_150FD514', self.guards)
        self.assertEqual(self.linked(0x80089D60 + 43 * 4, 4), struct.pack('>I', 0x150FD514))

    def test_dispatch_and_detachment(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
            from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A3,
                                           UC_MIPS_REG_PC, UC_MIPS_REG_SP, UC_MIPS_REG_V0)
        except ImportError:
            self.skipTest('Requires Unicorn for the MIPS callback')
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.hook_add(UC_HOOK_CODE, lambda uc, *_: uc.emu_stop(),
                     begin=0x1513D0A8, end=0x1513D0A8)
        cpu.mem_map(0, 0x100000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(0x15000000, self.linked(0x15000000, 0x1FA130))
        cpu.mem_write(0x82B20, self.linked(0x80082B20, 0x2E2A0))
        effect, actor, decal, stack = 0x25000, 0x26000, 0x27000, 0x40000
        payload = effect + 0x110

        def put(addr, fmt, *values):
            cpu.mem_write(addr, struct.pack('>' + fmt, *values))

        def get(addr, fmt):
            return struct.unpack('>' + fmt, cpu.mem_read(addr, struct.calcsize('>' + fmt)))

        # Model the original low-address loads with sentinel data. These
        # values are a test fixture, not a prediction of a hardware read.
        put(0x14, 'fff', -20, -30, -40)
        put(0xBE9A4, 'f', 1)
        put(effect + 0x71, 'B', 43)
        put(payload + 0x28, 'I', decal)
        put(payload + 0x54, 'HHB', 0x3456, 0x55AA, 1)
        put(decal + 0x38, 'f', 62)
        for stale in (False, True):
            for remaining in (0, 1, 10, 20, 50):
                with self.subTest(stale=stale, remaining=remaining):
                    put(effect + 0x34, 'fff', 11, 12, 13)
                    put(payload, 'I', actor if stale else 0)
                    put(payload + 8, '7f', 60, remaining, 0, 0, 0, 1, 2)
                    cpu.reg_write(UC_MIPS_REG_SP, stack)
                    cpu.reg_write(UC_MIPS_REG_A0, effect)
                    cpu.reg_write(UC_MIPS_REG_A3, 0)
                    cpu.emu_start(0x1513D070, 0x151FF000, count=2000)
                    self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), 0x1513D0A8)
                    self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), stack)
                    expected = {0: 0, 1: 6, 10: 60, 20: 60, 50: 0}[remaining]
                    self.assertEqual(get(effect + 0x2C, 'f'), (expected,))
                    self.assertEqual(get(effect + 0x5C, 'B'), (198,))
                    self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), int(remaining >= 1))
                    self.assertEqual(cpu.reg_read(UC_MIPS_REG_A3), int(remaining < 1))
                    self.assertEqual(get(payload, 'I'), (0,))
                    self.assertEqual(get(payload + 12, 'f'), (remaining - 1,))
                    self.assertEqual(get(payload + 0x54, 'HH'), (0x3456, 0x55AA))
                    x, z = (-20, -40) if stale else (11, 13)
                    self.assertEqual(get(effect + 0x34, 'fff'), (x, 12, z))
                    self.assertEqual(get(decal + 0x34, 'fff'), (x, 62, z))
