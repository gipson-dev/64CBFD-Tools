"""Differential replay for the alternate actor pass and its callback boundaries."""
import struct

ENTRY = 0x1504A730
POOL = 0x800CC2D0
END = 0x151FFFF0
ZERO = 0x100226F0
PRE, UPDATE, POST = 0x151FF000, 0x151FF010, 0x151FF020
ARGS = {0x1508295C: 3, 0x15060F28: 2, 0x1507D4F8: 1, 0x1504C8BC: 1,
        ZERO: 2, 0x150A11C4: 1, 0x150A278C: 1, PRE: 1, UPDATE: 1,
        0x1507E73C: 1, 0x1504AF10: 3, 0x15085710: 3, POST: 1,
        0x15061B4C: 0, 0x15080C64: 0}


def replay(code, cases=256):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(ZERO & ~4095, 4096)
    cpu.mem_write(ENTRY, code)

    def put(addr, value, fmt='I'):
        cpu.mem_write(addr & 0x1FFFFFFF, struct.pack('>' + fmt, value))

    def get(addr, n=4):
        return int.from_bytes(cpu.mem_read(addr & 0x1FFFFFFF, n), 'big')

    def hook(u, pc, size, _):
        args = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(ARGS[pc])]
        if pc == ZERO:
            assert args == [0x80180000 - 20, 6]
            u.mem_write(args[0] & 0x1FFFFFFF, bytes(6))
        events.append((pc, tuple(args), get(0x800C3E78, 1), get(0x800D154C),
                       get(0x800D35DC, 1), get(0x800CC284), get(0x800D1550)))
        if pc == UPDATE:
            if case % 7 == 0:
                put(args[0], 0)
            elif case % 4:
                put(args[0] + 0x10 + 4 * (case % 4), -17.25, 'f')
        if pc == 0x1504AF10:
            put(0x800CC2BA, (0, 5, 0x8003)[case % 3], 'H')
        u.reg_write(r.UC_MIPS_REG_V0, case // 3 % 3)
        u.reg_write(r.UC_MIPS_REG_PC, u.reg_read(r.UC_MIPS_REG_RA))

    for addr in ARGS:
        cpu.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
    for case in range(cases):
        events = []
        cpu.mem_write(0x80000, bytes(0x70000))
        cpu.mem_write(0x100000, bytes(0x10000))
        cpu.mem_write(0x17FF00, b'\xAB' * 256)
        for addr, value in ((0x800BE9F0, 17), (0x800BE728, 0x80100000),
                            (0x800BE9E4, 3), (0x800B0DF0, 0x80100100),
                            (0x800DBEF4, 0x80100200), (0x800DBF94, 0x80100600),
                            (0x80086008, PRE), (0x80086010, POST), (0x80086018, UPDATE),
                            (0x800D1548, 13), (0x800CC250, 55), (0x800CC2BC, 13)):
            put(addr, value)
        for addr, value in ((0x800BE9A0, 2), (0x800BE616, case & 1),
                            (0x8008FD8C, (0, 1, 6, 255)[case // 2 % 4]),
                            (0x800D18A8, case >> 4 & 1), (0x800CC2B8, 6),
                            (0x80100149, case >> 3 & 1), (0x8010014A, case >> 5 & 1)):
            put(addr, value, 'B')
        put(0x8008FDBC, case << 2, 'H')
        for addr, value in ((0x800BE9A4, (0.5, 3., 7.)[case % 3]),
                            (0x800991A8, -1.), (0x800991AC, 10.), (0x800991B0, 4.)):
            put(addr, value, 'f')
        for i in range(4):
            put(0x80100000 + 4*i, 0x80100900 + 6*i)
        for i in (0, 1, 4, 5, 13, 24):
            if case == 0:
                break
            actor = POOL + i * 0x32C
            player = 0x80101000 + i * 0x200
            camera = 0x80105000 + i * 0x400
            k = case + i
            for off, value in ((0, 1), (0xF4, 0xffffffff), (0xF8, 0x400000),
                               (0x184, (k & 7) << 28), (0x25C, (k & 2) << 8),
                               (0x31C, player), (0x318, camera if k % 3 else 0)):
                put(actor + off, value)
            for off, value in ((0x14, 5.), (0x18, -2. if k % 5 == 0 else 3.),
                               (0x1C, 2.), (0x48, 1.25)):
                put(actor + off, value, 'f')
            put(camera + 0x384, -1. if k & 1 else 2.75, 'f')
            put(camera + 0x37C, 3.25, 'f')
            put(actor + 0x12, 65535, 'H')
            put(actor + 0x38, 65534, 'H')
            for off, value in ((0x127, 255 if k & 1 else 2), (0x137, k & 1),
                               (0x1CA, 12), (0x274, 9), (0x2FA, int(k % 11 != 0)), (0x300, 9)):
                put(actor + off, value, 'B')
            put(player + 0x195, k % 9, 'B')
            put(player + 0x56, k % 4, 'B')
            put(player + 0x57, 1, 'B')
            put(0x800CBDA0 + 2*i, k % 4, 'H')
        cpu.reg_write(r.UC_MIPS_REG_SP, 0x80180000)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.emu_start(ENTRY, END, count=25000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END
        assert cpu.reg_read(r.UC_MIPS_REG_SP) == 0x80180000
        yield events, cpu.mem_read(0x80000, 0x70000), cpu.mem_read(0x100000, 0x10000)
