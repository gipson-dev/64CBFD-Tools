"""Execute the original post-update caller and three callbacks with scalar prototypes."""
import struct


def caller_replay(test, rom, code):
    import unicorn as uc
    from unicorn import mips_const as reg

    cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_MIPS32 | uc.UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x400000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(0x82B20, rom[0x2275E0:0x2575E0])
    cpu.mem_write(0x1502C164, rom[0x59614:0x59654])
    cpu.mem_write(0x15030468, code)
    for pc, end in ((0x15031E2C, 0x15031E7C), (0x150337E4, 0x15033838),
                    (0x15033E00, 0x15033E28)):
        cpu.mem_write(pc, rom[pc - 0x15000000 + 0x2D4B0:end - 0x15000000 + 0x2D4B0])
    node, actor, sp, stop = 0x80100000, 0x80110000, 0x80300000, 0x151FFF00

    def put(address, value, size=4):
        cpu.mem_write(address & 0xFFFFFF, value.to_bytes(size, 'big'))

    def read(address, size=4):
        return int.from_bytes(cpu.mem_read(address & 0xFFFFFF, size), 'big')

    def observe(cpu, pc, size, data):
        a = cpu.reg_read(reg.UC_MIPS_REG_A0)
        b = cpu.reg_read(reg.UC_MIPS_REG_A1)
        if pc == 0x15083E90:
            test.assertEqual(a, 1)
            cpu.reg_write(reg.UC_MIPS_REG_V0, actor)
        elif pc == 0x15030158:
            test.assertEqual((a, b), (node, 0))
            events.append('remove')
        elif pc == 0x1507C22C:
            test.assertEqual(a, 0)
            events.append('gate')
        else:
            test.assertEqual((a, b), (node, actor))
            test.assertEqual(read(node + 5, 1), 1)
            events.append(pc)

    for pc in (0x15083E90, 0x15030158, 0x1507C22C, 0x15031E2C, 0x150337E4, 0x15033E00):
        if pc in (0x15083E90, 0x15030158, 0x1507C22C):
            cpu.mem_write(pc, bytes.fromhex('03e0000800000000'))
        cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=pc, end=pc)
    put(0x800C3EE0, node)
    put(0x800BE9E4, 1)
    for index in (2, 15, 20):
        for gate in range(2):
            for phase in range(6):
                events = []
                cpu.mem_write(0x100000, bytes(128))
                put(node, 1, 1)
                put(node + 7, index, 1)
                put(node + 28, 0xFFFF, 2)
                put(node + 56, 10 + phase if index == 15 else phase)
                put(actor + 5, phase, 1)
                put(0x800BEAC0, gate, 1)
                put(0x800C3E70, 255, 1)
                put(sp + 36, stop)
                cpu.reg_write(reg.UC_MIPS_REG_SP, sp)
                cpu.emu_start(0x1502C164, stop, count=2000)
                test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), stop)
                test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), sp + 136)
                test.assertEqual(read(0x800C3E70, 1), 0)
                expected = [read(0x800841C0 + 4 * index)]
                if index == 2:
                    test.assertEqual(read(node + 56), (phase + 1) % 6)
                    table = 0x800902BC + 4 * min(phase, 5 - phase)
                    test.assertEqual(read(node + 24, 2), read(table) & 65535)
                elif index == 15:
                    test.assertEqual(read(node + 56), (11 + phase) % 16)
                    test.assertEqual(read(node + 60), int(phase == 5))
                    table = 0x800902FC + 4 * int(phase == 5)
                    test.assertEqual(read(node + 24, 2), read(table) & 65535)
                elif phase == 3:
                    expected.append('remove')
                if not gate:
                    expected.append('gate')
                test.assertEqual(events, expected)
