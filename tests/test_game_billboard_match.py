"""Verify the handwritten billboard callback and the descriptor that selects it."""
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows

C = Path(__file__).resolve().parents[2] / 'conker'
ENTRY, END = 0x150A6860, 0x151FF000
LOAD, SIN, COS = 0x15094F70, 0x15048A40, 0x150489B0
NODE, OUT, STACK = 0x100000, 0x110000, 0x180000
DESC, TABLE = 0x120000, 0x130000
COMBINE = {
    0: (0xFCFF99FF, 0xFF327F3F), 1: (0xFC121824, 0xFF33FFFF),
    2: (0xFCFFFFFF, 0xFFFCF279), 4: (0xFC123224, 0xFF67FFFF),
    5: (0xFCFFB3FF, 0xFF667F3F), 6: (0xEF182C0F, 0x0C184B50, 0xFC1235FF, 0xFFFFFE38),
}


class BillboardTest(unittest.TestCase):
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.elf = cls.image.read_bytes()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        offset = elf_slot_offset(cls.elf, ENTRY, 1856)
        cls.slot = cls.elf[offset:offset+1856]

    def test_registration_and_layout(self):
        self.assertEqual(self.slot, self.rom[0xD3D10:0xD4450])
        self.assertEqual(self.slot[-8:], bytes(8))
        rows = {n: r for _, n, r, _ in symbol_rows(self.elf)}
        for addr, size in ((ENTRY, 1848), (0x150A6A5C, 0), (0x150A6E3C, 0), (0x150A6F2C, 0)):
            self.assertEqual(rows[f'func_{addr:08X}'][1:3], (addr, size))
        field = 0x8008B4A8 + 14*52 + 8
        offset = 0x2275E0 + field - 0x80082B20
        self.assertEqual(struct.unpack_from('>I', self.rom, offset)[0], ENTRY)
        start, size = rows['func_151674F8'][1:3]
        pos = elf_slot_offset(self.elf, start, size)
        off = start - 0x15000000 + 0x2D4B0
        self.assertEqual(self.elf[pos:pos+size], self.rom[off:off+size])

    def test_draw(self):
        from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS64, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
        from unicorn import mips_const as r

        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS64 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x400000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(ENTRY, self.slot)

        def put(address, value, fmt='I'):
            cpu.mem_write(address, struct.pack('>' + fmt, value))

        def get(address, fmt='I'):
            return struct.unpack('>' + fmt, cpu.mem_read(address, struct.calcsize('>' + fmt)))[0]

        def helper(u, pc, size, _):
            a = [u.reg_read(r.UC_MIPS_REG_A0+i) & 0xFFFFFFFF for i in range(4)]
            calls.append(pc)
            if pc == LOAD:
                self.assertEqual(a, [OUT, DESC, 0x0203, 0])
                self.assertEqual(struct.unpack('>4I', u.mem_read(STACK-64, 16)), (0, 0, 0, 2))
                u.reg_write(r.UC_MIPS_REG_V0, OUT+8)
            else:
                self.assertEqual(a[0], 64)
                # Model a quarter-turn using exact single-precision helper returns.
                u.reg_write(r.UC_MIPS_REG_V0, 0x3F800000 if pc == SIN else 0)

        for pc in (LOAD, SIN, COS):
            cpu.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
            cpu.mem_write(pc, struct.pack('>III', 0x44820000, 0x03E00008, 0))
        put(0x8CA4C+12, DESC)
        put(0xDD1D0, 0.75, 'f')
        put(0xDD1D4, 0.5, 'f')
        put(0xD2C9C, 0x10000)
        guard = bytes([0xAA])*192
        coverage = set()
        cpu.hook_add(UC_HOOK_CODE, lambda u, pc, size, _: coverage.add(pc),
                     begin=ENTRY, end=ENTRY+1847)
        for case in range(768):
            calls = []
            flags = (0, 8, 16, 0x400, 0x1000, 0x2000, 0x2018, 0x1400)[case % 8]
            flags |= (0, 0x200, 0x4000)[case//8 % 3]
            if case & 8:
                flags |= 0x800
            if case & 16:
                flags |= 0x20
            if case % 13 == 0:
                flags |= 0x8000
            view = case % 4
            hidden = bool(flags & 0x8000 and case % 2)
            put(0xDBFF0+view*0x9A0+0x5F0, case % 2)
            bank = case//24 % 2
            put(0xBE9C0, bank, 'B')
            angle1, angle2 = bool(case & 64), bool(case & 128)
            cpu.mem_write(NODE, guard)
            cpu.mem_write(OUT-8, guard)
            base = NODE+16
            put(base+0x88, 0x203, 'H')
            for i, v in enumerate((-12, 27, 41, 6, 7)):
                put(base+0x8C+2*i, v, 'h')
            put(base+0x98, flags, 'H')
            put(base+0x9C, 0x4000 if angle1 else 0, 'H')
            put(base+0x9E, 0x4000 if angle2 else 0, 'H')
            put(base+0xA0, 3, 'B')
            put(base+0xA4, 87, 'B')
            indirect = case % 5 == 0
            put(DESC, 0x10000000 if indirect else 31)
            if case == 0:
                cpu.mem_map(0x10000000, 4096)
            put(0x10000008, 31)
            frame = 0 if indirect else 2
            hit = case % 3 == 0
            mode = next((v for bit, v in ((8, 1), (16, 2), (0x400, 4), (0x1000, 5),
                                          (0x2000, 6)) if flags & bit), 0)
            render = 1 if flags & 32 else 3 if flags & 0x2000 else 2
            old = [31 if case % 3 != 1 else -1, frame if case % 3 != 2 else -1,
                   render if case & 32 else -1, mode if case & 256 else -1,
                   87 if case & 512 else -1]
            cache = (0xDD1B4, 0xDD1B8, 0xDD1BC, 0xDD1BE, 0xDD1C6)
            for addr, value in zip(cache, old):
                put(addr, value, 'h')
            for i, v in enumerate((OUT, NODE, view)):
                cpu.reg_write(r.UC_MIPS_REG_A0+i, v)
            cpu.reg_write(r.UC_MIPS_REG_SP, STACK)
            cpu.reg_write(r.UC_MIPS_REG_RA, END)
            for i in range(5):
                cpu.reg_write(r.UC_MIPS_REG_S0+i, 111+i)
            before = cpu.mem_read(NODE, 192)
            cpu.emu_start(ENTRY, END, count=1000)
            self.assertEqual(cpu.reg_read(r.UC_MIPS_REG_PC), END)
            self.assertEqual(cpu.reg_read(r.UC_MIPS_REG_SP), STACK)
            self.assertEqual([cpu.reg_read(r.UC_MIPS_REG_S0+i) for i in range(5)], list(range(111,116)))
            expected = bytearray(before)
            packet = []
            offset = 0
            wanted = []
            if not hidden:
                if not hit:
                    wanted.append(LOAD)
                    offset = 8
                wanted += [SIN, COS] * (angle1 + angle2)
                old[0:2] = [31, frame]
                lo, hi = ((0, 14) if flags & 0x200 else
                          (-14, 0) if flags & 0x4000 else (-7, 7))
                for i, (x, y, z) in enumerate(((3, lo, -4.5), (-3, lo, 4.5),
                                                (-3, hi, 4.5), (3, hi, -4.5))):
                    if angle1:
                        y, z = z, -y
                    if angle2:
                        y, x = x, -y
                    struct.pack_into('>hhhH', expected, 16+64*bank+16*i,
                                     round(x)-12, round(y)+27, round(z)+41, 0)
                # The default path retains nonzero packed vertex bits in the
                # upper half of t2 during the 64-bit cache comparison.
                if old[3] != mode or mode == 0:
                    old[3] = mode
                    if hit:
                        packet.extend([0xE7000000, 0])
                    hit = False
                    packet.extend(COMBINE[mode])
                if flags & 0x800 and old[4] != 87:
                    old[4] = 87
                    packet.extend([0xFA000000, 87])
                if old[2] != render:
                    old[2] = render
                    if render != 3:
                        if hit:
                            packet.extend([0xE7000000, 0])
                        packet.extend([0xEF092C0F, 0x0F0A3238 if render == 1 else 0x504B50])
                packet.extend([0x01004008, 0xA0000000 | (base+bank*64), 0x05000402, 0, 0x05000604, 0])
            self.assertEqual(calls, wanted, case)
            self.assertEqual(cpu.mem_read(NODE, 192), expected, case)
            self.assertEqual([get(a, 'h') for a in cache], old, case)
            output = bytearray(guard)
            struct.pack_into('>' + 'I'*len(packet), output, offset+8, *packet)
            self.assertEqual(cpu.mem_read(OUT-8, 192), output, case)
            self.assertEqual(cpu.reg_read(r.UC_MIPS_REG_V0), OUT+offset+4*len(packet), case)
        self.assertEqual(len(coverage), 462)
