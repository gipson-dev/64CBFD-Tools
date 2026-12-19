"""Check save serialization and simulated EEPROM writes without opening a save file."""
import itertools
import struct
import unittest
from pathlib import Path
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
entry = 0x15006bec
cache, mark, alloc, status, write, left, right = (0x10024f10, 0x151dd4e0, 0x1502b5c8, 0x150859ac, 0x151dcef0, 0x100268a4, 0x10026800)

def engine(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_SP, UC_MIPS_REG_RA, UC_MIPS_REG_V0, UC_MIPS_REG_V1
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    for addr, size in [(0, 0x400000), (0x15000000, 0x200000), (0x10000000, 0x30000)]:
        u.mem_map(addr, size)
    u.mem_write(entry, code)

    def put(a, f, *v):
        u.mem_write(a, struct.pack('>' + f, *v))
    calls = []

    def helper(cpu, pc, size, data):
        args = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
        if pc in (left, right):
            x = args[0] << 32 | args[1]
            n = args[3] & 63
            r = x << n if pc == left else x >> n
            cpu.reg_write(UC_MIPS_REG_V0, r >> 32 & 0xffffffff)
            cpu.reg_write(UC_MIPS_REG_V1, r & 0xffffffff)
        else:
            calls.append((pc, tuple(args[:{cache: 0, mark: 3, alloc: 3, status: 2, write: 4}[pc]]), bytes(u.mem_read(0xbe358, 8)) if pc == mark else None))
            cpu.reg_write(UC_MIPS_REG_V0, {alloc: 0x120000, status: 0x89abcdef}.get(pc, 5))
    for pc in (cache, mark, alloc, status, write, left, right):
        put(pc, 'II', 0x03e00008, 0)
        u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)

    def execute(case):
        slot, skip, cached, pattern, width = case
        calls.clear()
        u.mem_write(0xbe358, bytes([165]) * 128)
        put(0x2ac5c, 'B', skip)
        put(0xbe3f0, 'I', 0x120008 if cached else 0)
        put(0xd2e4c, 'I', 0x130000)
        u.mem_write(0x130000, bytes(range(27)))
        u.mem_write(0xd2e60, bytes(range(27, 36)))
        put(0xbe3df, 'BB', 254, 193)
        put(0xbe3e8, 'I', 0xfedcba98)
        for j in range(3):
            gen, page = pattern[j]
            put(0xbe400 + 16 * j, 'i2xb', gen, page)
        widths = ([0] * 69, [8] * 69, [64, 32, 16, 1, 3] + [5] * 64, [1] * 69)[width]
        u.mem_write(0x120008, bytes(widths))
        vals = [0x8f9abbccddaabb00 + 19 * j for j in range(69)]
        put(0xc3a60, '69Q', *vals)
        u.reg_write(UC_MIPS_REG_RA, entry + 2048)
        u.reg_write(UC_MIPS_REG_SP, 0x200000)
        u.reg_write(UC_MIPS_REG_A0, slot)
        u.emu_start(entry, entry + 2048, count=50000)
        assert u.reg_read(UC_MIPS_REG_PC) == entry + 2048 and u.reg_read(UC_MIPS_REG_SP) == 0x200000
        page = max(set(range(4)) - {p for g, p in pattern if g >= 0})
        generation = pattern[slot][0] + 1 & 0x7fffffff
        assert bytes(u.mem_read(0xbe400 + slot * 16, 7)) == struct.pack('>I2xB', generation, page)
        buf = bytearray([165] * 128)
        buf[2:7] = struct.pack('>BI', slot, generation)
        buf[7:43] = bytes(range(36))
        buf[43:51] = bytes.fromhex('fec1cdeffedcba98')
        buf[51:120] = bytes(69)
        stream = ''.join((format(v & (1 << n) - 1, '0%db' % n) for v, n in zip(vals, widths) if n))
        for j in range(len(stream) // 8):
            buf[51 + j] = int(stream[8 * j:8 * j + 8], 2)
        struct.pack_into('>H', buf, 0, 204 + sum((buf[j] << j % 4 for j in range(2, 128))) & 65535)
        got = bytes(u.mem_read(0xbe358, 128))
        assert got == buf, (case, [(i, x, y) for i, (x, y) in enumerate(zip(got, buf)) if x != y][:8])
        expected = [] if skip else [(cache, (), None), (mark, (0x800be900, page * 16 + 19, 0x800be358), bytes([254]) * 8)]
        if not cached:
            expected.append((alloc, (0, 1, 7), None))
        expected.extend([(status, (0, 6), None), (cache, (), None)])
        if not skip:
            expected.append((write, (0x800be900, page * 16 + 4, 0x800be358, 128), None))
        assert calls == expected, (calls, expected)
    return execute

class SaveWriterTests(unittest.TestCase):

    def test_save_writer(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        image, binary = (root / 'build/conker.us.elf', root / 'conker.us.bin')
        if not image.exists() or not binary.exists():
            self.skipTest('Requires production ELF and retail binary')
        elf = image.read_bytes()
        at = elf_slot_offset(elf, entry, 1168)
        slot = elf[at:at + 1168]
        self.assertEqual(slot, binary.read_bytes()[0x3409c:0x3452c])
        try:
            run = engine(slot)
        except ImportError:
            self.skipTest('Requires Unicorn')
        patterns = [((-1, -1),) * 3, ((0, 1), (3, 2), (0x7fffffff, 3)), ((3, 0), (4, 3), (-1, -1)), ((1, 0), (2, 1), (3, 2))]
        for case in itertools.product(range(3), range(2), range(2), patterns, range(4)):
            with self.subTest(case=case):
                run(case)
