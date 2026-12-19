"""Check the retail HUD update's inherited spawn flag on the frame-driver path."""
from pathlib import Path
import struct
import unittest

from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_BIG_ENDIAN


class HudSpawnStackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (Path(__file__).resolve().parents[2] / 'conker/conker.us.bin').read_bytes()
        cls.base = 0x15000000 - 0x2D4B0

    def code(self, start, end):
        data = self.rom[start-self.base:end-self.base]
        decoder = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 | CS_MODE_BIG_ENDIAN)
        insns = list(decoder.disasm(data, start))
        self.assertEqual(len(insns) * 4, end - start)
        return insns

    def word(self, address):
        return struct.unpack_from('>I', self.rom, address-self.base)[0]

    def test_driver_register(self):
        # The branch at 15018914 executes the LUI in its delay slot.
        # Every path to the wrapper also executes the following ADDIU.
        self.assertEqual(self.word(0x15018918), 0x3C11800C)
        self.assertEqual(self.word(0x1501891C), 0x2631E9D0)
        for ins in self.code(0x1501878C, 0x15018DFC):
            if ins.mnemonic.startswith('b') or ins.mnemonic == 'j':
                dest = int(ins.op_str.split(', ')[-1], 0)
                if not 0x15018918 <= ins.address < 0x15018B60:
                    self.assertFalse(0x15018918 < dest <= 0x15018B60, hex(ins.address))
            if 0x15018920 <= ins.address <= 0x15018B64:
                self.assertNotEqual(ins.op_str.split(',')[0], '$s1', hex(ins.address))
        for site, target in [(0x15018B60, 0x15019414), (0x15019434, 0x1517ABB0),
                             (0x1501944C, 0x1508F0A4), (0x1508F0AC, 0x1508F0D4),
                             (0x1508F0B4, 0x1508F9F4)]:
            self.assertEqual(self.word(site), 0x0C000000 | ((target >> 2) & 0x3FFFFFF))

    def test_inherited_word(self):
        # Offsets relative to func_15019414's SP after its prologue.
        def frame(pc):
            self.assertEqual(self.word(pc) >> 16, 0x27BD)
            return struct.unpack('>h', self.rom[pc-self.base+2:pc-self.base+4])[0]

        self.assertEqual(self.word(0x1517ABD4), 0xAFB1001C)  # sw s1
        for start, end, slot in [(0x1517ABD8, 0x1517AD00, '0x1c($sp)'),
                                 (0x15019414, 0x15019454, '-0x24($sp)'),
                                 (0x1508F0A4, 0x1508F0BC, '-0xc($sp)')]:
            for ins in self.code(start, end):
                if ins.mnemonic.startswith('s'):
                    self.assertFalse(ins.op_str.endswith(slot))
        saved = frame(0x1517ABB0) + 0x1C
        wrapper = frame(0x1508F0A4)
        self.assertEqual(self.word(0x1508FB30), 0x8FAA0044)  # lw t2
        self.assertEqual(saved, wrapper + frame(0x1508F9F4) + 0x44)
        self.assertEqual(saved, -0x24)
        # The intervening update's outgoing argument area is below this slot.
        offset = saved - wrapper - frame(0x1508F0D4)
        self.assertEqual(offset, 0x3C)
        for ins in self.code(0x1508F0D8, 0x1508F7B0):
            self.assertNotIn('$sp,', ins.op_str)
            if ins.op_str.endswith('($sp)') and ins.mnemonic.startswith('s'):
                start = int(ins.op_str.split(', ')[-1].split('(')[0] or '0', 0)
                size = {'sw': 4, 'sb': 1, 'sh': 2, 'swc1': 4, 'sdc1': 8}[ins.mnemonic]
                self.assertTrue(start + size <= offset or start >= offset + 4)

    def test_explicit_clear_paths(self):
        stores = [i.address for i in self.code(0x1508F9F4, 0x1508FB30)
                  if i.mnemonic == 'sw' and i.op_str.endswith('0x44($sp)')]
        self.assertEqual(stores, [0x1508FAB4, 0x1508FAB8])
        for pc in stores:
            self.assertEqual(self.word(pc), 0xAFA00044)
        self.assertEqual(self.word(0x1508FAA8) >> 16, 0x1720)  # bnez t9

    def test_gate_boundaries(self):
        # Execute the actual timer arithmetic, including taken branch delay slots.
        code = {i.address: i for i in self.code(0x1508FA74, 0x1508FAC0)}
        for value in (0, 90, 91, 239, 240, 479, 480, 719, 720, 959, 960,
                      1199, 1200, 1439, 1440, 1679, 1680, 65535):
            for seed in (0, 0x800BE9D0):
                r = {'$v0': value, '$zero': 0, '0x44($sp)': seed, '0x3c($sp)': -1}
                pc, pending = 0x1508FA74, None
                while pc != 0x1508FAC0:
                    ins = code[pc]
                    op = ins.mnemonic
                    args = ins.op_str.split(', ')
                    d = args[0]
                    pc, pending = pending or pc + 4, None
                    if op == 'b':
                        pending = int(d, 0)
                    elif op == 'bnez':
                        if r[d]:
                            pending = int(args[1], 0)
                    elif op == 'lui':
                        r[d] = int(args[1], 0) << 16
                    elif op == 'div':
                        r['lo'] = r[args[-2]] // r[args[-1]]
                    elif op == 'mflo':
                        r[d] = r['lo']
                    elif op == 'sw':
                        r[args[1]] = r[d]
                    elif op in ('lw', 'move'):
                        r[d] = r[args[1]]
                    else:
                        x = r[args[1]]
                        y = r[args[2]] if args[2].startswith('$') else int(args[2], 0)
                        r[d] = {'slti': lambda: int(x < y), 'addiu': lambda: x + y,
                                'sll': lambda: x << y, 'addu': lambda: x + y,
                                'subu': lambda: x - y, 'or': lambda: x | y}[op]()
                self.assertEqual(r['0x44($sp)'], seed if 91 <= value < 1440 else 0)
                if value > 90:
                    self.assertEqual(r['$s7'], max(0, 6 - value // 240) * 9)
